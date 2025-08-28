import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import create_response, create_error_response, get_dynamodb_table
from botocore.exceptions import ClientError
from decimal import Decimal

def lambda_handler(event, context):
    """TODO詳細取得"""
    try:
        # パスパラメータからIDを取得
        todo_id = event.get('pathParameters', {}).get('id')
        if not todo_id:
            return create_error_response(400, 'VALIDATION_ERROR', 'TODO ID is required')
        
        # DynamoDB から取得
        table = get_dynamodb_table()
        
        try:
            response = table.get_item(
                Key={'id': todo_id}
            )
        except ClientError as e:
            print(f"DynamoDB Error: {str(e)}")
            return create_error_response(500, 'INTERNAL_ERROR', 'Database error')
        
        # アイテムが存在しない場合
        if 'Item' not in response:
            return create_error_response(404, 'NOT_FOUND', 'TODO not found')
        
        todo_item = response['Item']
        
        # Decimal型をfloat型に変換してレスポンス
        def convert_decimal(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            return obj
        
        # dummyフィールドを除外してレスポンス
        response_item = {k: convert_decimal(v) for k, v in todo_item.items() if k != 'dummy'}
        
        return create_response(200, response_item)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return create_error_response(500, 'INTERNAL_ERROR', 'Internal server error')