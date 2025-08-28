#!/usr/bin/env python3

import os
import sys
import json

# 環境変数設定
os.environ['DYNAMODB_LOCAL'] = 'true'
os.environ['TABLE_NAME'] = 'local-todos'
os.environ['REGION'] = 'ap-northeast-1'

# Lambda関数のパスを追加
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lambda'))

# Lambda関数をインポート
from create.lambda_function import lambda_handler as create_handler

def test_create_todo():
    """TODO作成のテスト"""
    event = {
        'body': json.dumps({
            'title': 'ローカルテスト用TODO',
            'description': 'Lambda関数の直接テスト',
            'priority': 'high'
        })
    }
    
    try:
        response = create_handler(event, None)
        print("Create TODO Test:")
        print(f"Status Code: {response['statusCode']}")
        print(f"Body: {response['body']}")
        return response
    except Exception as e:
        print(f"Error in create_todo: {e}")
        return None

if __name__ == '__main__':
    print("Quick Lambda function test")
    print("=" * 30)
    
    test_create_todo()