import sys
from datetime import datetime
from typing import List
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP

# ==========================================
# 状態管理 (Data Models)
# ==========================================
class ActionLog(BaseModel):
    timestamp: str
    action: str
    result: str

class WorkingContextState:
    def __init__(self):
        self.core_objective: str = "未設定 (set_core_objective ツールで設定してください)"
        self.current_task: str = "未設定 (update_current_task ツールで設定してください)"
        self.summarized_history: str = "まだ履歴はありません。"
        self.recent_actions: List[ActionLog] = []
        
        # 設定値
        self.max_recent_actions: int = 5
        self.max_result_length: int = 2000

state = WorkingContextState()

# ==========================================
# MCPサーバーの初期化
# ==========================================
mcp = FastMCP("WorkingContextOptimizer")

# ==========================================
# Resources
# ==========================================
@mcp.resource("working-context://state")
def get_current_state() -> str:
    """現在のワーキングコンテキスト（最適化された状態）を取得します。"""
    recent_logs = ""
    for i, log in enumerate(state.recent_actions):
        recent_logs += f"**Step {i+1} [{log.timestamp}]**\n- Action: {log.action}\n- Result: {log.result}\n\n"
    
    if not recent_logs:
        recent_logs = "直近の行動履歴はありません。"

    markdown = f"""# 1. Current Task (現在の最優先タスク)
{state.current_task}

---
# 2. Core Objective & Constraints (大目標と前提条件)
{state.core_objective}

---
# 3. Summarized History (これまでの経緯の要約)
{state.summarized_history}

---
# 4. Recent Actions (直近の行動と結果)
{recent_logs}"""

    if len(state.recent_actions) >= state.max_recent_actions:
        markdown += "\n> ⚠️ System Warning: Recent Actionsが上限に達しています。`compress_history` ツールを使って履歴を要約してください。\n"
        
    return markdown

# ==========================================
# Tools
# ==========================================
@mcp.tool()
def set_core_objective(objective: str) -> str:
    """大目標（Core Objective）を設定します。"""
    state.core_objective = objective
    return "Core Objective updated successfully."

@mcp.tool()
def update_current_task(task: str) -> str:
    """現在の最優先タスク（Current Task）を更新します。"""
    state.current_task = task
    return "Current Task updated successfully."

@mcp.tool()
def log_action(action: str, result: str) -> str:
    """直近の行動とその結果をログに記録します。"""
    if len(result) > state.max_result_length:
        result = result[:state.max_result_length] + "\n...[truncated due to length]"
        
    log = ActionLog(
        timestamp=datetime.now().strftime("%H:%M:%S"),
        action=action,
        result=result
    )
    state.recent_actions.append(log)
    return "Action logged successfully."

@mcp.tool()
def compress_history(new_summary: str) -> str:
    """履歴を要約し、Recent Actions をクリアします。"""
    state.summarized_history = new_summary
    state.recent_actions.clear()
    return "History compressed and recent actions cleared."

def main():
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()
