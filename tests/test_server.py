import pytest
from mcp_working_context_optimizer.server import (
    state, 
    set_core_objective, 
    update_current_task,
    log_action, 
    compress_history,
    get_current_state
)

@pytest.fixture(autouse=True)
def reset_state():
    """各テストの前に状態をリセットする"""
    state.core_objective = "未設定"
    state.current_task = "未設定"
    state.summarized_history = "まだ履歴はありません。"
    state.recent_actions.clear()
    state.max_recent_actions = 5
    state.max_result_length = 2000

def test_set_core_objective():
    result = set_core_objective("新しい目標")
    assert result == "Core Objective updated successfully."
    assert state.core_objective == "新しい目標"

def test_update_current_task():
    result = update_current_task("今のタスク")
    assert result == "Current Task updated successfully."
    assert state.current_task == "今のタスク"

def test_log_action_trimming():
    """長すぎるログが正しくトリミングされるかのテスト"""
    state.max_result_length = 10
    log_action("test_action", "123456789012345")
    
    assert len(state.recent_actions) == 1
    assert "1234567890" in state.recent_actions[0].result
    assert "truncated" in state.recent_actions[0].result

def test_compress_history():
    log_action("action1", "result1")
    assert len(state.recent_actions) == 1
    
    result = compress_history("要約された履歴")
    assert result == "History compressed and recent actions cleared."
    assert state.summarized_history == "要約された履歴"
    assert len(state.recent_actions) == 0  # クリアされていること

def test_get_current_state_warning():
    """上限に達した際に警告文が出力されるかのテスト"""
    state.max_recent_actions = 2
    log_action("action1", "result1")
    log_action("action2", "result2")
    
    markdown = get_current_state()
    assert "⚠️ System Warning:" in markdown
