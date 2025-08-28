#!/bin/bash

echo "Starting local TODO development environment..."

# DynamoDB Localを起動
echo "Starting DynamoDB Local..."
docker-compose up -d dynamodb-local

# DynamoDB Localの起動を待機
echo "Waiting for DynamoDB Local to start..."
sleep 5

# テーブルを作成
echo "Creating local table..."
python setup_local_table.py

# ローカルAPIサーバーを起動
echo "Starting local API server..."
python local_server.py