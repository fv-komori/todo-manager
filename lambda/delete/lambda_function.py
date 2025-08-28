import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import create_response, create_error_response, get_dynamodb_table
from botocore.exceptions import ClientError

def lambda_handler(event, context):
    """TODO削除"""
    try:
        # パスパラメータからIDを取得
        todo_id = event.get('pathParameters', {}).get('id')
        if not todo_id:
            return create_error_response(400, 'VALIDATION_ERROR', 'TODO ID is required')
        
        # DynamoDB テーブル取得
        table = get_dynamodb_table()
        
        # アイテムの存在確認
        try:
            response = table.get_item(Key={'id': todo_id})
        except ClientError as e:
            print(f"DynamoDB Error: {str(e)}")
            return create_error_response(500, 'INTERNAL_ERROR', 'Database error')
        
        if 'Item' not in response:
            return create_error_response(404, 'NOT_FOUND', 'TODO not found')
        
        # アイテム削除
        try:
            table.delete_item(Key={'id': todo_id})
        except ClientError as e:
            print(f"DynamoDB Delete Error: {str(e)}")
            return create_error_response(500, 'INTERNAL_ERROR', 'Delete failed')
        
        return create_response(200, {
            'message': 'TODO deleted successfully',
            'id': todo_id
        })
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return create_error_response(500, 'INTERNAL_ERROR', 'Internal server error')