import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import (
    create_response, 
    create_error_response, 
    get_dynamodb_table,
    validate_todo_data,
    get_current_time
)
from botocore.exceptions import ClientError
from decimal import Decimal

def lambda_handler(event, context):
    """TODO更新"""
    try:
        # パスパラメータからIDを取得
        todo_id = event.get('pathParameters', {}).get('id')
        if not todo_id:
            return create_error_response(400, 'VALIDATION_ERROR', 'TODO ID is required')
        
        # リクエストボディの解析
        try:
            body = json.loads(event['body'])
        except (json.JSONDecodeError, TypeError, KeyError):
            return create_error_response(400, 'VALIDATION_ERROR', 'Invalid JSON body')
        
        # バリデーション（更新時はtitleは必須ではない）
        validation_error = validate_todo_data(body, required_fields=[])
        if validation_error:
            return create_error_response(400, 'VALIDATION_ERROR', validation_error)
        
        # DynamoDB テーブル取得
        table = get_dynamodb_table()
        
        # 既存のアイテムを取得
        try:
            response = table.get_item(Key={'id': todo_id})
        except ClientError as e:
            print(f"DynamoDB Error: {str(e)}")
            return create_error_response(500, 'INTERNAL_ERROR', 'Database error')
        
        if 'Item' not in response:
            return create_error_response(404, 'NOT_FOUND', 'TODO not found')
        
        existing_item = response['Item']
        
        # 更新する属性を準備
        update_expression = "SET updated_at = :updated_at"
        expression_attribute_values = {
            ':updated_at': get_current_time()
        }
        
        # 各フィールドの更新処理
        if 'title' in body:
            update_expression += ", title = :title"
            expression_attribute_values[':title'] = body['title']
        
        if 'description' in body:
            update_expression += ", description = :description"
            expression_attribute_values[':description'] = body['description']
        
        if 'priority' in body:
            update_expression += ", priority = :priority"
            expression_attribute_values[':priority'] = body['priority']
        
        if 'due_date' in body:
            if body['due_date']:
                update_expression += ", due_date = :due_date"
                expression_attribute_values[':due_date'] = body['due_date']
            else:
                # due_dateをクリアする場合
                update_expression += " REMOVE due_date"
        
        if 'completed' in body:
            update_expression += ", completed = :completed"
            expression_attribute_values[':completed'] = body['completed']
        
        # DynamoDB更新実行
        try:
            response = table.update_item(
                Key={'id': todo_id},
                UpdateExpression=update_expression,
                ExpressionAttributeValues=expression_attribute_values,
                ReturnValues='ALL_NEW'
            )
        except ClientError as e:
            print(f"DynamoDB Update Error: {str(e)}")
            return create_error_response(500, 'INTERNAL_ERROR', 'Update failed')
        
        updated_item = response['Attributes']
        
        # Decimal型をfloat型に変換してレスポンス
        def convert_decimal(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            return obj
        
        # dummyフィールドを除外してレスポンス
        response_item = {k: convert_decimal(v) for k, v in updated_item.items() if k != 'dummy'}
        
        return create_response(200, response_item)
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return create_error_response(500, 'INTERNAL_ERROR', 'Internal server error')