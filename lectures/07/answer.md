# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：Plan: 36 to add, 0 to change, 0 to destroy.
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
# aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：Apply complete! Resources: 36 added, 0 changed, 0 destroyed.
- STEP 4 の `cloudfront_distribution_id`：E2H2X3ZLOCJRYQ
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：HTTP/2 401
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

2026-12-07T06:01:13.643000+00:00（UTC、AWS CLIによるLambda直接呼び出し）

```text
Using model: us.amazon.nova-lite-v1:0
Bedrock response: {"output": {"message": {"content": [{"text": "1. **ユーザーの反応とフィードバック**: ユーザーの反応とフィードバックを確認することで、システムの使いやすさや改善点を把握できます。\n\n2. **エラーの発生状況**: エラーやバグの発生状況をチェックし、ユーザーが遭遇する可能性のある問題点を特定します。\n\n3. **チャットの品質**: AIの回答の適切性と正確性を評価し、期待される品質基準に沿っているか確認します。\n\n4. **システムのパフォーマンス**: 応答時間や処理速度などのシステムパフォーマンスを確認し、ユーザー体験を向上させるための改善点を見つけます。\n\n5. **セキュリティとプライバシー**: データの取り扱い方やセキュリティ対策を点検し、ユーザーの個人情報が適切に保護されているか確認します。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 25, "outputTokens": 182, "totalTokens": 207, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
REPORT RequestId: e028743c-7de3-4f21-8988-fac86288ea6e	Duration: 6639.34 ms	Billed Duration: 6996 ms	Memory Size: 128 MB	Max Memory Used: 92 MB	Init Duration: 356.24 ms
```

- 気づき・疑問：自分のアカウントでNova Liteを直接試すと、日次トークン枠を理由に ThrottlingException が返った。教材のLambdaにはこのエラー時に講座の共有Bedrockロールを使う処理がある。CloudWatch Logsで共有ロールへの切り替えとNova Liteの応答を確認した。

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：初回デプロイと実装の再デプロイ・比較を実施。招待ユーザーによるブラウザからの初回ログインと回答表示は確認待ち。
- やったこと：配布タグ `lec07-start` を基に、ローカルで画面の本番ビルド、Terraform の書式確認と構成検証を行った。講座用StudentロールでSSO接続し、非公開のstate用S3バケットを作成。us-east-1でS3バックエンドに接続した。
- 構成と公開範囲（配布コードから確認）：CloudFront の画面と設定ファイルは HTTP 200。元の S3 は非公開。Cognito は招待制で、トークンを付けずに API Gateway の POST /chat を呼ぶと HTTP 401 だった。Lambda が Bedrock を呼び、CloudWatch Logs にモデル名、usage、実行時間が記録された。
- ローカル検証：`npm ci` と `npm run build` が成功。`terraform fmt -check`、`terraform init -backend=false -lockfile=readonly`、`terraform validate` が成功。Terraform は 1.17.2。
- 月額試算の設計：1人 × 1日10回 × 20日 = 月200問。ログで観測した入力25、出力182トークンが毎回続くと仮定すると、推論費は 200 × (25 × 0.00006 ＋ 182 × 0.00024) ÷ 1000 = 約0.009036米ドル／月。無料枠控除前。S3、API Gateway、配信、Lambda、ログ等は含まない。[AWS公式の地域別単価](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonBedrock/current/us-east-1/index.json)
- AI ツールを使った箇所と、自分で確かめた範囲：受講者がStudentロールとCLI接続を確認し、デプロイを依頼した。CodexがTerraformの計画と適用、実装変更、HTTP応答とクラウド上の比較ログの検証を行った。招待ユーザーによるブラウザからの初回ログインと回答表示は確認待ち。
- 気づき・疑問：

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：Lambda の maxTokens を512から128へ変更。出力を抑えたとき、5項目の説明を最後まで返せるか確認するため。
- plan の差分（最後の行と、変わるリソース）：Plan: 0 to add, 1 to change, 0 to destroy. Lambda の source_code_hash をインプレース更新した。適用結果は0件追加、1件変更、0件削除。
- 変更の前後の結果（同じ質問での違い）：公開アプリを構成するLambdaにAWS CLIから同じ質問「AIチャットを公開した後に確認する項目を5つ挙げ、それぞれの理由を一文で説明してください。」を空の履歴で各1回送った。入力はいずれも25トークン。変更前は182トークンで5項目すべてを説明し、end_turnで終了（6639.34 ms）。変更後は128トークンで4項目目の冒頭で途切れ、max_tokensで終了（6561.36 ms）。上限短縮で回答が未完になった。時間差は各1回の観測。
- 戻し方と、戻した結果：maxTokensを512に戻し、Lambdaだけが更新対象であることをplanで確認してから再適用する。現在の公開版は128のまま。切り戻しは未実施。

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 削除前の確認：Terraformの削除計画は追加0・変更0・削除36件。対象は初回に作成した36件とすべて一致した。招待ユーザーは初回パスワード変更待ち（FORCE_CHANGE_PASSWORD）。確認時点のCloudWatch Logsで確認できた応答は、比較用のLambda直接呼び出し2件。画面経由の応答を確認できるよう、削除計画の適用は保留した。
- 片付けの状況：利用中。アプリ動作の確認・提出後に利用終了時期を決め、アプリとstate用バケットを削除する予定。
- `terraform destroy` の最後の行：
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：
