# mcp-working-context-optimizer

AIエージェントのワーキングコンテキスト（作業記憶）を最適化するための [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) サーバーです。行動履歴を簡潔な要約へと蒸留し、明確な大目標を維持することで、コンテキストの肥大化と「Lost in the Middle（目的の忘却）」現象を防ぎます。

## 🌟 解決する課題

現在の自律型AIエージェント（Cline、Cursor、その他カスタムエージェントなど）は、ツール実行ログやエラーメッセージをすべてそのままコンテキストウィンドウ（プロンプト）に追記する傾向があります。
この素朴なアプローチは、すぐに以下の問題を引き起こします：

1. **コンテキスト肥大化とOOM**: トークン上限の超過や、KVキャッシュの爆発によるローカルLLMサーバーのメモリ枯渇（OOMクラッシュ）。
2. **Lost in the Middle**: エージェントが直近の長大なエラーログに気を取られ、本来の「大目標（Core Objective）」を忘却してしまう現象。

## 💡 解決策: デュアルトラック・メモリ

このMCPサーバーは、エージェントのための外部の「ワーキングメモリ」として機能します。以下の構造化されたコンテキストを強制します：

- **Current Task**: 今まさに取り組むべき直近のタスクやユーザーの指示。
- **Core Objective**: 最終的な大目標と前提条件（決して要約されず、常にアテンションを向ける）。
- **Summarized History**: 過去の経緯を圧縮した要約。
- **Recent Actions**: 直近数ステップの生のログ（肥大化を防ぐため自動的にトリミングされます）。

直近の行動ログが上限に達すると、サーバーはエージェントに対して「履歴を要約してログをクリアする」よう警告を出し、エージェント自身のコンテキストを常にクリーンな状態に保たせます。

## 🚀 インストール方法

Python 3.10以上が必要です。[`uv`](https://github.com/astral-sh/uv) の使用を推奨します。

```bash
# リポジトリのクローン
git clone [https://github.com/your-username/mcp-working-context-optimizer.git](https://github.com/your-username/mcp-working-context-optimizer.git)
cd mcp-working-context-optimizer

# uv (または pip) でインストール
uv pip install -e .
```

## ⚙️ 使い方 / 設定

MCPクライアント（Claude Desktop, Cursor, Clineなど）で使用するには、MCP設定ファイル（例: `mcp_config.json` や `claude_desktop_config.json`）に以下を追加します：

```json
{
  "mcpServers": {
    "working-context-optimizer": {
      "command": "mcp-working-context-optimizer"
    }
  }
}
```

*(注意: 環境によっては、絶対パスでの指定や `uvx` 経由での起動が必要になる場合があります)*。

## 🛠️ 提供されるリソースとツール

### リソース (Resources)

- `working-context://state`: 現在のワーキングコンテキストを最適化されたMarkdown形式で返します。エージェントは文脈を見失った際や、新しいタスクを始める際にこれを読み込みます。

### ツール (Tools)

- `set_core_objective(objective: str)`: プロジェクトの大目標や前提条件を設定します。
- `update_current_task(task: str)`: 現在の最優先タスク（最新の指示）を設定します。
- `log_action(action: str, result: str)`: ツール実行のアクションと結果を記録します。結果が長すぎる場合、メモリ保護のため自動的に2000文字でトリミングされます。
- `compress_history(new_summary: str)`: エージェントがこれまでの履歴を要約する際に使用します。呼び出されると要約が更新され、同時に直近のアクションログがクリア（解放）されます。

## 🤖 エージェントのワークフロー例

1. エージェントはユーザーのプロンプトを読み、`set_core_objective` と `update_current_task` を呼び出します。
2. 別のツール（ファイル読み込みやコマンド実行など）を実行し、その結果をエージェント自身のプロンプトに抱え込まずに `log_action` でこのMCPサーバーに記録します。
3. 次のステップを考えるため、エージェントは `working-context://state` を読み込みます。
4. もし `working-context://state` の末尾に「上限に達しました」という警告があれば、エージェントは `compress_history` を呼び出して過去のアクションを要約し、メモリをクリーンアップします。

## 📄 ライセンス

本プロジェクトは Apache License 2.0 の下で公開されています。詳細は [LICENSE](LICENSE) ファイルをご覧ください。
