import os
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS
import boto3
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()

# Lambdaフォルダをパスに追加
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'lambda'))

# Lambda関数をインポート
from list.lambda_function import lambda_handler as list_handler
from create.lambda_function import lambda_handler as create_handler
from get.lambda_function import lambda_handler as get_handler
from update.lambda_function import lambda_handler as update_handler
from delete.lambda_function import lambda_handler as delete_handler

app = Flask(__name__)
CORS(app)

# DynamoDB Local設定
if os.getenv('DYNAMODB_LOCAL') == 'true':
    os.environ['AWS_ACCESS_KEY_ID'] = 'dummy'
    os.environ['AWS_SECRET_ACCESS_KEY'] = 'dummy'
    os.environ['AWS_DEFAULT_REGION'] = 'ap-northeast-1'

# 環境変数設定
os.environ['TABLE_NAME'] = 'local-todos'
os.environ['REGION'] = 'ap-northeast-1'

def create_mock_event(method, path, body=None, query_params=None, path_params=None):
    """Lambda関数用のモックイベント作成"""
    event = {
        'httpMethod': method,
        'path': path,
        'queryStringParameters': query_params,
        'pathParameters': path_params or {},
        'headers': {
            'Content-Type': 'application/json'
        }
    }
    
    if body:
        event['body'] = body
    
    return event

def lambda_response_to_flask(lambda_response):
    """Lambda応答をFlask応答に変換"""
    status_code = lambda_response.get('statusCode', 200)
    body = lambda_response.get('body', '{}')
    
    if isinstance(body, str):
        import json
        try:
            body = json.loads(body)
        except:
            body = {'message': body}
    
    return jsonify(body), status_code

@app.route('/todos', methods=['GET'])
def get_todos():
    """TODO一覧取得"""
    event = create_mock_event('GET', '/todos', query_params=request.args.to_dict())
    response = list_handler(event, None)
    return lambda_response_to_flask(response)

@app.route('/todos', methods=['POST'])
def create_todo():
    """TODO作成"""
    import json
    event = create_mock_event('POST', '/todos', body=json.dumps(request.json))
    response = create_handler(event, None)
    return lambda_response_to_flask(response)

@app.route('/todos/<todo_id>', methods=['GET'])
def get_todo(todo_id):
    """TODO詳細取得"""
    event = create_mock_event('GET', f'/todos/{todo_id}', path_params={'id': todo_id})
    response = get_handler(event, None)
    return lambda_response_to_flask(response)

@app.route('/todos/<todo_id>', methods=['PUT'])
def update_todo(todo_id):
    """TODO更新"""
    import json
    event = create_mock_event('PUT', f'/todos/{todo_id}', 
                             body=json.dumps(request.json), 
                             path_params={'id': todo_id})
    response = update_handler(event, None)
    return lambda_response_to_flask(response)

@app.route('/todos/<todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """TODO削除"""
    event = create_mock_event('DELETE', f'/todos/{todo_id}', path_params={'id': todo_id})
    response = delete_handler(event, None)
    return lambda_response_to_flask(response)

@app.route('/health', methods=['GET'])
def health_check():
    """ヘルスチェック"""
    return jsonify({'status': 'ok', 'message': 'Local API server is running'})

if __name__ == '__main__':
    print("Starting local TODO API server...")
    print("DynamoDB Local:", os.getenv('DYNAMODB_LOCAL', 'false'))
    print("Table Name:", os.environ.get('TABLE_NAME'))
    
    # テーブル作成を試行（エラーは無視）
    try:
        dynamodb = boto3.resource(
            'dynamodb',
            endpoint_url='http://localhost:8000',
            aws_access_key_id='dummy',
            aws_secret_access_key='dummy',
            region_name='ap-northeast-1'
        )
        
        table = dynamodb.create_table(
            TableName='local-todos',
            KeySchema=[{'AttributeName': 'id', 'KeyType': 'HASH'}],
            AttributeDefinitions=[
                {'AttributeName': 'id', 'AttributeType': 'S'}
            ],
            ProvisionedThroughput={'ReadCapacityUnits': 5, 'WriteCapacityUnits': 5}
        )
        print("Table created!")
    except Exception as e:
        print(f"Table creation skipped (may already exist): {e}")
    
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('PORT', 3001)),
        debug=True
    )