import boto3
import os
from dotenv import load_dotenv

load_dotenv()

def create_local_table():
    """DynamoDB Localにテーブルを作成"""
    
    # DynamoDB Localに接続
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
    
    table_name = os.environ.get('TABLE_NAME', 'local-todos')
    
    # テーブルの存在確認
    try:
        table = dynamodb.Table(table_name)
        table.load()
        print(f"Table '{table_name}' already exists")
        return table
    except:
        pass
    
    # テーブル作成
    print(f"Creating table '{table_name}'...")
    
    table = dynamodb.create_table(
        TableName=table_name,
        KeySchema=[
            {
                'AttributeName': 'id',
                'KeyType': 'HASH'
            }
        ],
        AttributeDefinitions=[
            {
                'AttributeName': 'id',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'created_at',
                'AttributeType': 'S'
            },
            {
                'AttributeName': 'dummy',
                'AttributeType': 'S'
            }
        ],
        GlobalSecondaryIndexes=[
            {
                'IndexName': 'created_at-index',
                'KeySchema': [
                    {
                        'AttributeName': 'dummy',
                        'KeyType': 'HASH'
                    },
                    {
                        'AttributeName': 'created_at',
                        'KeyType': 'RANGE'
                    }
                ],
                'Projection': {
                    'ProjectionType': 'ALL'
                },
                'BillingMode': 'PAY_PER_REQUEST'
            }
        ],
        BillingMode='PAY_PER_REQUEST'
    )
    
    # テーブル作成完了を待機
    table.wait_until_exists()
    print(f"Table '{table_name}' created successfully!")
    
    return table

def add_sample_data(table):
    """サンプルデータを追加"""
    from datetime import datetime, timedelta
    import uuid
    
    current_time = datetime.utcnow()
    
    sample_todos = [
        {
            'id': str(uuid.uuid4()),
            'title': '会議資料の作成',
            'description': '来週の企画会議用の資料を作成する',
            'priority': 'high',
            'due_date': (current_time + timedelta(days=3)).isoformat() + 'Z',
            'completed': False,
            'created_at': current_time.isoformat() + 'Z',
            'updated_at': current_time.isoformat() + 'Z',
            'dummy': 'all'
        },
        {
            'id': str(uuid.uuid4()),
            'title': 'システムメンテナンス',
            'description': 'サーバーのセキュリティアップデート',
            'priority': 'medium',
            'due_date': (current_time + timedelta(days=7)).isoformat() + 'Z',
            'completed': False,
            'created_at': (current_time - timedelta(hours=2)).isoformat() + 'Z',
            'updated_at': (current_time - timedelta(hours=2)).isoformat() + 'Z',
            'dummy': 'all'
        },
        {
            'id': str(uuid.uuid4()),
            'title': 'レポート提出',
            'description': '月次活動レポートの作成・提出',
            'priority': 'low',
            'completed': True,
            'created_at': (current_time - timedelta(days=1)).isoformat() + 'Z',
            'updated_at': (current_time - timedelta(hours=5)).isoformat() + 'Z',
            'dummy': 'all'
        }
    ]
    
    print("Adding sample data...")
    for todo in sample_todos:
        table.put_item(Item=todo)
        print(f"Added: {todo['title']}")
    
    print("Sample data added successfully!")

if __name__ == '__main__':
    print("Setting up local DynamoDB table...")
    table = create_local_table()
    
    # サンプルデータを追加するか確認
    add_samples = input("Add sample data? (y/n): ").lower().strip() == 'y'
    if add_samples:
        add_sample_data(table)