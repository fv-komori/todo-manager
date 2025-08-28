# TODO Manager

AWS Lambda(Python)とDynamoDBを使用したサーバーレスTODOアプリケーション

## 🚀 デモ

**本番URL**: https://d1f48at231fdf4.cloudfront.net  
**API Endpoint**: https://tmlmmoslv3.execute-api.ap-northeast-1.amazonaws.com/dev

## 🏗️ アーキテクチャ

- **フロントエンド**: React SPA
- **バックエンド**: AWS Lambda (Python 3.9)
- **データベース**: DynamoDB  
- **API**: API Gateway (REST)
- **ホスティング**: S3 + CloudFront
- **インフラ**: Terraform

## 機能

- ✅ TODO作成・編集・削除
- ✅ 完了状態の切り替え
- ✅ 優先度設定（高・中・低）
- ✅ 期限設定
- ✅ フィルタリング・ソート
- ✅ レスポンシブデザイン

## プロジェクト構成

```
todo-manager/
├── docs/                   # ドキュメント
├── terraform/               # インフラ設定
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   └── environments/
│       └── dev/
│           └── terraform.tfvars
├── lambda/                  # Lambda関数
│   ├── common.py           # 共通ライブラリ
│   ├── list/               # TODO一覧取得
│   ├── create/             # TODO作成
│   ├── get/                # TODO詳細取得
│   ├── update/             # TODO更新
│   └── delete/             # TODO削除
└── frontend/               # React SPA
    ├── public/
    └── src/
        ├── components/
        ├── hooks/
        ├── services/
        ├── styles/
        └── utils/
```

## 前提条件

- Node.js 16以上
- Terraform 1.0以上
- AWS CLI設定済み
- Python 3.9以上

## セットアップ

### 1. リポジトリクローン

```bash
git clone <repository-url>
cd todo-manager
```

### 2. インフラデプロイ

```bash
cd terraform/environments/dev
terraform init
terraform plan
terraform apply
```

### 3. 環境変数設定

Terraformの出力から取得したAPI Gateway URLを設定：

```bash
cd frontend
echo "REACT_APP_API_URL=<terraform_output_api_gateway_url>" > .env
```

### 4. フロントエンドビルド・デプロイ

```bash
npm install
npm run build

# S3にアップロード
aws s3 sync build/ s3://<terraform_output_s3_bucket_name>

# CloudFrontキャッシュクリア
aws cloudfront create-invalidation --distribution-id <distribution-id> --paths "/*"
```

## API仕様

### エンドポイント

| メソッド | パス | 説明 |
|---------|------|------|
| GET | /todos | TODO一覧取得 |
| POST | /todos | TODO作成 |
| GET | /todos/{id} | TODO詳細取得 |
| PUT | /todos/{id} | TODO更新 |
| DELETE | /todos/{id} | TODO削除 |

### リクエスト例

#### TODO作成
```bash
curl -X POST <api-url>/todos \
  -H "Content-Type: application/json" \
  -d '{
    "title": "新しいタスク",
    "description": "タスクの説明",
    "priority": "high",
    "due_date": "2024-01-15T09:00:00.000Z"
  }'
```

#### TODO一覧取得（フィルタ付き）
```bash
curl "<api-url>/todos?completed=false&priority=high&sort=due_date&order=asc"
```

## 開発

### ローカル開発

フロントエンドの開発サーバー起動：

```bash
cd frontend
npm start
```

### テスト実行

```bash
cd frontend
npm test
```

## デプロイ

### 開発環境
```bash
cd terraform/environments/dev
terraform apply
```

### 本番環境
```bash
cd terraform/environments/prod
terraform apply
```

## 監視・ログ

- **Lambda logs**: CloudWatch Logs
- **API Gateway**: アクセスログ、エラーログ
- **メトリクス**: CloudWatch Metrics

## トラブルシューティング

### CORS エラー
- API GatewayのCORS設定を確認
- フロントエンドのAPIベースURLを確認

### Lambda関数エラー
- CloudWatch Logsを確認
- 環境変数（TABLE_NAME, REGION）を確認

### DynamoDB接続エラー
- IAMロールの権限を確認
- テーブル名の設定を確認

## ライセンス

MIT License

## 作成者

TODO Manager Development Team