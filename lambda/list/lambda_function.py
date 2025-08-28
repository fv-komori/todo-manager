import json
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from common import create_response, create_error_response, get_dynamodb_table
from boto3.dynamodb.conditions import Key
from decimal import Decimal

def lambda_handler(event, context):
    """TODO一覧取得"""
    try:
        # クエリパラメータ取得
        query_params = event.get('queryStringParameters') or {}
        completed_filter = query_params.get('completed')
        priority_filter = query_params.get('priority')
        sort_key = query_params.get('sort', 'created_at')
        sort_order = query_params.get('order', 'desc')
        
        # DynamoDB操作
        table = get_dynamodb_table()
        
        # GSIを使用してクエリまたは全体スキャン
        try:
            if sort_key == 'created_at':
                # GSIを使用してクエリ
                response = table.query(
                    IndexName='created_at-index',
                    KeyConditionExpression=Key('dummy').eq('all'),
                    ScanIndexForward=(sort_order == 'asc')
                )
                todos = response['Items']
            else:
                # 他のソートキーの場合は全体スキャン
                response = table.scan()
                todos = response['Items']
        except Exception as query_error:
            print(f"Query/Scan error: {str(query_error)}")
            # GSIエラーの場合はフォールバックとして全体スキャン
            response = table.scan()
            todos = response['Items']
            
            # ソート処理
            reverse = (sort_order == 'desc')
            if sort_key == 'due_date':
                # due_dateがNoneの場合は最後に配置
                todos.sort(key=lambda x: x.get('due_date') or 'zzz', reverse=reverse)
            elif sort_key == 'priority':
                # 優先度順: high -> medium -> low
                priority_order = {'high': 1, 'medium': 2, 'low': 3}
                todos.sort(key=lambda x: priority_order.get(x.get('priority', 'medium'), 2), reverse=reverse)
            else:
                todos.sort(key=lambda x: x.get(sort_key, ''), reverse=reverse)
        
        # フィルタリング処理
        if completed_filter is not None:
            completed_bool = completed_filter.lower() == 'true'
            todos = [todo for todo in todos if todo.get('completed', False) == completed_bool]
        
        if priority_filter:
            todos = [todo for todo in todos if todo.get('priority') == priority_filter]
        
        # Decimal型をfloat型に変換（JSON serialization対応）
        def convert_decimal(obj):
            if isinstance(obj, Decimal):
                return float(obj)
            return obj
        
        # レスポンス作成
        todos_response = []
        for todo in todos:
            todo_item = {}
            for key, value in todo.items():
                if key != 'dummy':  # dummyフィールドは除外
                    todo_item[key] = convert_decimal(value)
            todos_response.append(todo_item)
        
        return create_response(200, {
            'todos': todos_response,
            'count': len(todos_response)
        })
        
    except Exception as e:
        print(f"Lambda execution error: {str(e)}")
        import traceback
        print(f"Traceback: {traceback.format_exc()}")
        return create_error_response(500, 'INTERNAL_ERROR', f'Internal server error: {str(e)}')