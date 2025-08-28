# デプロイ手順書

## 前提条件

### 必要なツール
- AWS CLI 2.x
- Terraform 1.0以上
- Node.js 16以上
- Git

### AWS設定
```bash
aws configure
# Access Key ID、Secret Access Key、リージョンを設定
```

### 権限確認
使用するIAMユーザー/ロールに以下の権限が必要：
- DynamoDB
- Lambda
- API Gateway
- S3
- CloudFront
- IAM（ロール作成用）

## 初回デプロイ

### Step 1: リポジトリ準備
```bash
git clone <repository-url>
cd todo-app
```

### Step 2: Terraform State用S3バケット作成（任意）
```bash
aws s3 mb s3://todo-app-terraform-state-dev --region ap-northeast-1
```

### Step 3: インフラデプロイ
```bash
cd terraform/environments/dev
terraform init
terraform validate
terraform plan
terraform apply
```

### Step 4: 出力値の確認と記録
```bash
terraform output
```

以下の値を記録：
- `api_gateway_url`
- `s3_bucket_name`
- `cloudfront_domain_name`

### Step 5: フロントエンド環境変数設定
```bash
cd ../../../frontend
echo "REACT_APP_API_URL=<api_gateway_url>" > .env
```

### Step 6: フロントエンドビルド・デプロイ
```bash
npm install
npm run build
aws s3 sync build/ s3://<s3_bucket_name> --delete
```

### Step 7: CloudFrontキャッシュ無効化
```bash
aws cloudfront create-invalidation --distribution-id <distribution-id> --paths "/*"
```

## 更新デプロイ

### バックエンド（Lambda関数）更新
```bash
cd terraform/environments/dev
terraform plan
terraform apply
```

### フロントエンド更新
```bash
cd frontend
npm run build
aws s3 sync build/ s3://<s3_bucket_name> --delete
aws cloudfront create-invalidation --distribution-id <distribution-id> --paths "/*"
```

## 環境別デプロイ

### 開発環境 (dev)
```bash
cd terraform/environments/dev
terraform workspace select dev || terraform workspace new dev
terraform apply -var-file="terraform.tfvars"
```

### ステージング環境 (staging)
```bash
cd terraform/environments/staging
terraform workspace select staging || terraform workspace new staging
terraform apply -var-file="terraform.tfvars"
```

### 本番環境 (prod)
```bash
cd terraform/environments/prod
terraform workspace select prod || terraform workspace new prod
terraform apply -var-file="terraform.tfvars"
```

## CI/CD パイプライン

### GitHub Actions設定例
```yaml
# .github/workflows/deploy.yml
name: Deploy TODO App

on:
  push:
    branches: [ main ]

jobs:
  terraform:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Terraform
        uses: hashicorp/setup-terraform@v2
        
      - name: Terraform Init
        run: terraform init
        working-directory: terraform/environments/dev
        
      - name: Terraform Apply
        run: terraform apply -auto-approve
        working-directory: terraform/environments/dev
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}

  frontend:
    needs: terraform
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          
      - name: Install dependencies
        run: npm install
        working-directory: frontend
        
      - name: Build
        run: npm run build
        working-directory: frontend
        env:
          REACT_APP_API_URL: ${{ secrets.API_GATEWAY_URL }}
          
      - name: Deploy to S3
        run: aws s3 sync build/ s3://${{ secrets.S3_BUCKET_NAME }} --delete
        working-directory: frontend
        env:
          AWS_ACCESS_KEY_ID: ${{ secrets.AWS_ACCESS_KEY_ID }}
          AWS_SECRET_ACCESS_KEY: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
```

## 動作確認

### 1. API動作確認
```bash
# TODO一覧取得
curl -X GET "<api_gateway_url>/todos"

# TODO作成
curl -X POST "<api_gateway_url>/todos" \
  -H "Content-Type: application/json" \
  -d '{"title":"テストTODO","priority":"medium"}'
```

### 2. フロントエンド確認
ブラウザで CloudFront URL にアクセス

### 3. データベース確認
```bash
aws dynamodb scan --table-name dev-todos --region ap-northeast-1
```

## ロールバック手順

### Terraform変更のロールバック
```bash
cd terraform/environments/dev
git checkout <previous-commit>
terraform plan
terraform apply
```

### フロントエンドのロールバック
```bash
cd frontend
git checkout <previous-commit>
npm run build
aws s3 sync build/ s3://<s3_bucket_name> --delete
aws cloudfront create-invalidation --distribution-id <distribution-id> --paths "/*"
```

## リソース削除

### 全リソース削除
```bash
cd terraform/environments/dev
terraform destroy
```

### 個別リソース削除
```bash
terraform destroy -target=aws_lambda_function.todo_functions
```

## トラブルシューティング

### Terraform エラー

#### State Lock エラー
```bash
terraform force-unlock <lock-id>
```

#### プロバイダー認証エラー
```bash
aws sts get-caller-identity
```

### Lambda デプロイエラー

#### ZIPファイル作成エラー
```bash
cd lambda/list
zip -r lambda-list.zip .
```

#### 権限エラー
- IAMロールの権限を確認
- Lambda実行ロールのトラストポリシーを確認

### S3 デプロイエラー

#### バケットアクセス拒否
```bash
aws s3api get-bucket-policy --bucket <bucket-name>
```

#### CORS設定エラー
- API GatewayのCORS設定を確認
- S3バケットのCORS設定を確認

## 監視・アラート設定

### CloudWatch アラーム
```bash
aws cloudwatch put-metric-alarm \
  --alarm-name "lambda-error-rate" \
  --alarm-description "Lambda function error rate" \
  --metric-name Errors \
  --namespace AWS/Lambda \
  --statistic Sum \
  --period 300 \
  --threshold 5 \
  --comparison-operator GreaterThanThreshold
```

### ログ監視
```bash
aws logs describe-log-groups --log-group-name-prefix "/aws/lambda/dev-todo"
```

## 参考資料

- [Terraform AWS Provider Documentation](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [AWS Lambda Developer Guide](https://docs.aws.amazon.com/lambda/)
- [React Deployment Guide](https://create-react-app.dev/docs/deployment/)