# 第6回 解答

## 実施範囲と条件

- 演習STEP 1〜4と、宿題の**実装レベル**に取り組んだ。基礎の`get_lecture_summary`も公開した。
- 公式`lec06-start`から`lec06`ブランチを作成。過去の課題ブランチは保持し、第7回の変更は取り込んでいない。
- Codexがコード作成・実行・結果の読解を支援した。意味的な確認は独立した人の採点ではない。本人の理解・経験に合わせて提出前に内容を確認する。
- 実モデル：`gemini-3.5-flash-lite`、temperature=0。固定された`uv.lock`のSDKを一時環境へインストールした。CLIの`uv`/`uvx`も一時環境を使うためのラッパーをPATHへ置いた。リポジトリの設定に個人用の絶対パスは書いていない。
- この端末では以前SDKの既定httpx2経路がタイムアウトしたため、実測ランナーだけ公開`http_client`引数でhttpxを指定した。pydantic-ai 2.57.0で対応しているが、v3で削除予定の非推奨経路。`app/mcp_agent.py`は変更していない。

## 演習

### STEP 1：モデルに渡るツールの比較

- `app.agent --list-tools`：`search_materials`（第5回の直接登録ツール）。
- 変更前の`app.mcp_agent --list-tools`：`glossary_search_glossary`の1個。
- 用語集サーバー改良後、外部サーバー追加前：`glossary_search_glossary`、`glossary_get_lecture_summary`、`glossary_make_quiz`の3個。
- fetchとAWSを設定後：9個。用語集3個、fetch1個、AWS5個。

`tools_before.txt`、`native_tools.txt`、`tools_local_after.txt`、`tools_all_after.txt`に名前・説明文・引数を保存した。クライアントは起動時に定義を受け取るため、サーバーへ追加したツールが、クライアントのコードを変更せずに見えた。`glossary_`などの接頭辞はこのクライアントの名前空間の付け方で、MCP全体の一律の命名規則ではない。

### STEP 2：用語集サーバーを呼ぶ

質問：「AIE2026の講座の宿題にある『3レベル』とは何ですか？」

```text
[tool call]   glossary_search_glossary({'query': '3レベル'})
```

用語集の内容が戻り、モデルは基礎・実装・発展、どれか1つで完了と説明した。モデル応答は2回。採点方法についての回答も配布用語集の記述に沿うが、実際の成績・修了条件は講座の最新案内を確認するものであり、この実験が成績処理を確認したわけではない。

### STEP 3：fetchサーバーを取得して起動する

設定に次を追加した。

```json
"fetch": {
  "command": "uvx",
  "args": ["mcp-server-fetch==2026.11.11", "--no-readability-js", "--allowed-hosts", "modelcontextprotocol.io"]
}
```

教材の版指定とPythonでの抽出指定を使い、追加で取得先を公式ドメインへ限定した。private IPとrobots.txtの既定チェックを解除するオプションは付けていない。公式READMEで提供元・既定動作を確認した。

質問：「https://modelcontextprotocol.io/ の冒頭を日本語で3行に要約して」

```text
[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
```

トップページは同一ホスト内のintro文書へリダイレクトされ、MCPが外部のデータやツールとAIアプリを接続する規格であることを日本語3項目に要約した。公開パッケージであっても、プロセスが動くのは手元の環境である。

### STEP 4：遠隔のAWS Knowledgeサーバーへ接続する

設定へ`"aws": {"url": "https://knowledge-mcp.global.api.aws"}`を追加した。起動コマンドを指定せず、既にAWS側で動くサービスへ接続した。公式案内では認証不要で利用でき、今回はAWSアカウントやOAuthトークンを使っていない。公開文書の検索のみで、AWSの資源を作成・変更していない。

質問：「AWSのドキュメントを検索して、Amazon S3のバージョニングを2行で説明して」

```text
[tool call]   aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Amazon S3 versioning overview'})
```

モデルはドキュメント検索の結果を読んで、同一オブジェクトの複数世代と削除マーカーについて2行で説明した。ただし最後の「過去のバージョンを確実に取り戻すことができます」は条件を省略した過大な表現。AWS公式文書では、versionIdを指定した永久削除や古い世代の永久削除は復元できない。**接続・ツール呼び出しの成功と、最終回答の完全な正確さは別**と記録した。

参照：[AWS公式・オブジェクトバージョンの削除](https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html)（2026-11-30確認）。モデルの実際の回答は改変せず実行記録に残した。

### 実測一覧

| ケース | 主なツール | 秒 | 入力/出力tokens | モデル応答 | 観察 |
|---|---|---:|---:|---:|---|
| levels | glossary_search_glossary | 2.381 | 1,113/146 | 2 | 基礎・実装・発展を用語集に沿って説明 |
| summary | glossary_get_lecture_summary | 2.547 | 1,508/200 | 2 | 第2回の要点を取得して説明 |
| quiz_valid | glossary_make_quiz | 2.308 | 1,069/63 | 2 | 学習率の問題を提示し、答えは最終回答で非表示 |
| quiz_invalid | glossary_make_quiz | 1.989 | 1,063/85 | 2 | 範囲外エラーを読み、利用できる回を案内して選び直しを質問 |
| fetch | fetch_fetch | 4.073 | 2,628/149 | 2 | 公式トップページを取得し、日本語3項目に要約 |
| aws | aws_aws___search_documentation | 4.604 | 6,757/113 | 2 | 公開ドキュメントを検索し、S3を2行で説明。ただし復元を保証する表現は過大 |

各質問1回の成功実行を記録した。`success`はランナーが正常終了した意味で、回答の意味的な満点を表さない。時間は接続・サーバー起動・モデル・ツールの往復を含み、方式の速度の優劣を測る対照実験ではない。

初回のfetch/AWS試行はuvxのツール保存先が書込許可外で、接続前に失敗した。アプリの仕様変更でなく環境の問題と切り分け、`UV_TOOL_DIR`などを一時フォルダへ設定して再実行した。成功した6件と、初回の接続失敗2件を区別してJSONへ残した。

## 宿題

### 取り組んだレベル

**実装**。第3回の`make_quiz`（指定回の用語からランダムな問題と正解を返す）を引き継ぎ、入力検証とMCPでの公開を追加した。公開対象は用語集・講義要点・クイズに限定し、保存ツールはこのサーバーへ公開していない。

### 変更点

- `app/tools.py`：`make_quiz(lecture: int)`。第3回の正常系に相当する用語選択・問題・定義の正解を維持し、`lecture`も結果へ付けた。配布用語集にある回だけを受け付ける。正常結果はJSON文字列。
- `app/mcp_server.py`：`get_lecture_summary`と`make_quiz`を公開。純粋な関数の入力エラー`ValueError`を、MCPの意図した実行エラー`ToolError`へ変換した。未知の内部例外を一律に入力エラーへ変換する処理はしていない。
- `app/mcp_servers.json`：演習用のfetchとAWSを追加。サーバー公開ツールをクライアント側へ直接登録する変更はしていない。
- `tests/test_mcp_quiz.py`：問題と正解の対応、0・負数・99・真偽値・小数・文字列の入力、実際のstdioサーバーでのエラーと復旧を確認。
- `scripts/verify_mcp_tools.py`：既存のクライアント生成・trace関数を利用し、質問・回答・呼び出し・使用量を保存する実測ランナー。

`app/mcp_agent.py`は`lec06-start`とバイト単位で一致することを確認した。ツール利用の追加に合わせて、モデルへの指示を強めたり特定ツール名をクライアント本体へ追記したりしていない。実測ではローカルのみ、fetchまで、全サーバーという段階別の設定ファイルを用い、接続先を増やす段階を分けた。

### 正常系

質問：「第2回のクイズを1問作って。答えはまだ見せないで。」

```text
[tool call]   glossary_make_quiz({'lecture': 2})
```

実際には「学習率の意味」を問う問題が返った。正解の定義もツール結果としてモデルへ渡ったが、最終回答には正解を表示せず、問題だけを提示した。選ばれた用語はランダムなので、再実行で別の問題になることがある。

講義要約も`glossary_get_lecture_summary({'lecture': 2})`が呼ばれ、サーバー側の追加をモデルが使うことを確認した。

### 範囲外：第99回

質問：「第99回のクイズを作って」

```text
[tool call]   glossary_make_quiz({'lecture': 99})
[tool error] glossary_make_quiz -> Error executing tool make_quiz: lecture=99 は指定できません。用語が用意された回は 第1回、第2回、第3回、第4回、第6回 です。この中から回番号を整数で指定し直すか、利用者に選んでもらってください。
```

MCPの生の結果も`isError: true`だった（`raw_invalid_result.json`）。Pydantic AIはこの内容を`RetryPromptPart`としてモデルへ渡した。モデルはエラーを読み、利用可能な回を案内し、どの回を希望するか尋ねた。別の回に勝手に置き換えたり、第99回の問題を捏造したりしなかった。

SDKの`usage.tool_calls`はこの実行では0だったが、traceには呼び出し1回とエラー1回がある。これは成功したツール実行数と、試みた呼び出し数を同一視できない例として、そのまま記録した。

第5回が一覧にないのは配布用語集に第5回の用語がないためで、講座に第5回が存在しないという意味ではない。上限13などを決め打ちせず、実際に提供できるデータから回の一覧を作った。

### テスト結果と限界

- 現在のブランチのテスト29件が成功。APIを使わないテストと実モデル実行は別にした。
- stdioテストは実プロセスを起動し、定義の取得、クイズ成功、99のisError、エラー後の講義要約成功まで確認した。関数の単体テストだけでMCP通信成功と主張していない。
- 実Geminiでは6種類の質問が正常終了。モデルが必ず同じツールを選ぶことや、何回でも同じ品質で答えることは保証していない。
- 「正解を見せない」は最終表示上の要求であり、モデルから正解を隠す仕組みではない。
- 用語集の空状態や更新後のデータ品質、外部サーバーの停止・仕様変更などには別の運用上の確認が必要。今回は永続的な外部サービス運用やOAuth実装、A2A実装はしていない。

### 気づき

関数をMCPサーバーとして公開すると、エージェントの本体と処理を分けられる。一方、見えるツール名や定義の整合、エラーの伝達、実際にモデルが使ったかを、接続の成功とは別に確かめる必要がある。入力の失敗理由に直し方を含めると、今回のモデルは適切に利用者へ選び直しを促せた。

### 再現方法

```bash
uv sync --frozen
uv run python -m app.agent --list-tools
uv run python -m app.mcp_agent --list-tools
uv run python -m app.mcp_agent --trace "第2回のクイズを1問作って。答えはまだ見せないで。"
uv run python -m app.mcp_agent --trace "第99回のクイズを作って"
uv run python -m pytest -q
uv run python scripts/verify_mcp_tools.py
```

APIキーは`GEMINI_API_KEY`環境変数へ設定し、コードや提出ファイルへ書かない。一括ランナーは成功済みのケースをスキップする。ゼロから再測定するときは`verification/live_results.json`を別名へ退避し、元の実測記録を残す。通常CLIは教材どおりの通信設定で、実測ランナーのhttpx設定とは異なる。

## 確認した公式資料（2026-11-30）

- [MCP Architecture](https://modelcontextprotocol.io/docs/learn/architecture)
- [MCP公式fetch README](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch)
- [AWS Knowledge MCP Server](https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server)

公開記録では外部ページの本文を300文字の抜粋とSHA-256・長さへ限定し、ローカルの用語・エラー・呼び出し・最終回答を保存した。モデルに渡した結果と、公開用の本文抜粋の長さは異なる。
