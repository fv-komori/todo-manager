import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import (
    create_response, 
    create_error_response, 
    get_dynamodb_table,
    validate_todo_data,
    create_todo_item
)
from decimal import Decimal

def lambda_handler(event, context):
    """TODO作成"""
    try:
        # リクエストボディの解析
        try:
            body = json.loads(event['body'])
        except (json.JSONDecodeError, TypeError, KeyError):
            return create_error_response(400, 'VALIDATION_ERROR', 'Invalid JSON body')
        
        # バリデーション
        validation_error = validate_todo_data(body, required_fields=['title'])
        if validation_error:
            return create_error_response(400, 'VALIDATION_ERROR', validation_error)
        
        # TODO アイテム作成
        todo_item = create_todo_item(body)
        
        # DynamoDB に保存
        table = get_dynamodb_table()
        table.put_item(Item=todo_item)
        
        # Decimal型をfloat型に変換してレスポンス
        def convert_decimal(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            return obj
        
        # dummyフィールドを除外してレスポンス
        response_item = {k: convert_decimal(v) for k, v in todo_item.items() if k != 'dummy'}
        
        return create_response(201, response_item)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return create_error_response(500, 'INTERNAL_ERROR', 'Internal server error')