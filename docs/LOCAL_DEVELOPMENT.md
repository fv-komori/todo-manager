# ローカル開発環境セットアップ

## 前提条件

- Docker & Docker Compose
- Python 3.9以上
- Node.js 16以上

## セットアップ手順

### 1. 依存関係インストール

```bash
# バックエンド（Python）
cd local-dev
pip install -r requirements.txt

# フロントエンド（React）
cd ../frontend
npm install
```

### 2. DynamoDB Local起動

```bash
cd local-dev
docker-compose up -d dynamodb-local
```

### 3. テーブル作成 & サンプルデータ投入

```bash
python setup_local_table.py
# サンプルデータを追加するか選択: y
```

### 4. ローカルAPIサーバー起動

```bash
python local_server.py
```

### 5. フロントエンド起動（別ターミナル）

```bash
cd frontend
npm start
```

## 簡単起動（ワンコマンド）

```bash
cd local-dev
./start_local.sh
```

## 動作確認

### APIテスト

```bash
cd local-dev
python test_api.py
```

### 手動APIテスト

```bash
# ヘルスチェック
curl http://localhost:3001/health

# TODO一覧取得
curl http://localhost:3001/todos

# TODO作成
curl -X POST http://localhost:3001/todos \
  -H "Content-Type: application/json" \
  -d '{
    "title": "テストTODO",
    "description": "ローカルテスト用",
    "priority": "high"
  }'
```

### フロントエンド確認

ブラウザで http://localhost:3000 にアクセス

## 開発サーバー構成

- **フロントエンド**: http://localhost:3000
- **API サーバー**: http://localhost:3001  
- **DynamoDB Local**: http://localhost:8000

## トラブルシューティング

### DynamoDB Local接続エラー

```bash
# コンテナ状態確認
docker ps

# ログ確認
docker logs dynamodb-local

# 再起動
docker-compose restart dynamodb-local
```

### Python import エラー

Lambda関数のパスが正しく設定されているか確認：

```bash
cd local-dev
python -c "import sys; print(sys.path)"
```

### CORS エラー

API サーバーが正しく起動しているか確認：

```bash
curl http://localhost:3001/health
```

## 開発ワークフロー

1. **Lambda関数修正** → APIサーバー自動リロード
2. **React修正** → ブラウザ自動リロード
3. **テスト実行** → `python test_api.py`

## ログ確認

### APIサーバーログ

ターミナルに出力される Flask ログを確認

### DynamoDB Local ログ

```bash
docker logs dynamodb-local -f
```

### DynamoDB データ確認

```bash
# AWS CLI を使用（DynamoDB Local向け）
aws dynamodb scan \
  --table-name local-todos \
  --endpoint-url http://localhost:8000 \
  --region ap-northeast-1
```

## 停止方法

```bash
# APIサーバー停止
Ctrl+C

# DynamoDB Local停止
cd local-dev
docker-compose down
```