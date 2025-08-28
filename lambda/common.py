import json
import uuid
import boto3
from datetime import datetime
from typing import Dict, Any, Optional

def create_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    """共通レスポンス作成関数"""
    return {
        'statusCode': status_code,
        'headers': {
            'Content-Type': 'application/json',
            'Access-Control-Allow-Origin': '*',
            'Access-Control-Allow-Methods': 'GET, POST, PUT, DELETE, OPTIONS',
            'Access-Control-Allow-Headers': 'Content-Type'
        },
        'body': json.dumps(body, ensure_ascii=False, default=str)
    }

def create_error_response(status_code: int, error_code: str, message: str) -> Dict[str, Any]:
    """エラーレスポンス作成関数"""
    return create_response(status_code, {
        'error': {
            'code': error_code,
            'message': message
        }
    })

def get_current_time() -> str:
    """現在時刻をISO 8601形式で取得"""
    return datetime.utcnow().isoformat() + 'Z'

def generate_uuid() -> str:
    """UUID v4を生成"""
    return str(uuid.uuid4())

def validate_todo_data(data: Dict[str, Any], required_fields: list = None) -> Optional[str]:
    """TODO データのバリデーション"""
    if required_fields is None:
        required_fields = ['title']
    
    # 必須フィールドのチェック
    for field in required_fields:
        if field not in data or not data[field]:
            return f"'{field}' is required"
    
    # タイトルの長さチェック
    if 'title' in data and len(data['title']) > 200:
        return "Title must be 200 characters or less"
    
    # 説明の長さチェック
    if 'description' in data and len(data['description']) > 1000:
        return "Description must be 1000 characters or less"
    
    # 優先度のチェック
    if 'priority' in data and data['priority'] not in ['high', 'medium', 'low']:
        return "Priority must be one of: high, medium, low"
    
    return None

def create_todo_item(data: Dict[str, Any], todo_id: str = None) -> Dict[str, Any]:
    """TODO アイテム作成"""
    current_time = get_current_time()
    
    todo_item = {
        'id': todo_id or generate_uuid(),
        'title': data['title'],
        'description': data.get('description', ''),
        'priority': data.get('priority', 'medium'),
        'due_date': data.get('due_date'),
        'completed': data.get('completed', False),
        'created_at': current_time,
        'updated_at': current_time,
        'dummy': 'all'  # GSI用の固定値
    }
    
    # None値を除去
    return {k: v for k, v in todo_item.items() if v is not None}

def get_dynamodb_table():
    """DynamoDB テーブル取得"""
    import os
    
    # ローカル環境の場合はDynamoDB Localに接続
    if os.getenv('DYNAMODB_LOCAL') == 'true':
        dynamodb = boto3.resource(
            'dynamodb',
            endpoint_url='http://localhost:8000',
            aws_access_key_id='dummy',
            aws_secret_access_key='dummy',
            region_name='ap-northeast-1'
        )
    else:
        dynamodb = boto3.resource('dynamodb')
    
    table_name = os.environ['TABLE_NAME']
    return dynamodb.Table(table_name)