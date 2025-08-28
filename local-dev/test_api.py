#!/usr/bin/env python3
"""
ローカルAPIの動作確認スクリプト
"""

import requests
import json
import time

BASE_URL = "http://localhost:3001"

def test_health():
    """ヘルスチェック"""
    print("=== Health Check ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_create_todo():
    """TODO作成テスト"""
    print("\n=== Create TODO ===")
    todo_data = {
        "title": "APIテスト用TODO",
        "description": "ローカルAPIの動作確認用",
        "priority": "high",
        "due_date": "2024-02-01T10:00:00.000Z"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/todos",
            json=todo_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {json.dumps(result, indent=2, ensure_ascii=False)}")
        return result.get('id') if response.status_code == 201 else None
    except Exception as e:
        print(f"Error: {e}")
        return None

def test_get_todos():
    """TODO一覧取得テスト"""
    print("\n=== Get TODOs ===")
    try:
        response = requests.get(f"{BASE_URL}/todos")
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Count: {result.get('count', 0)}")
        for todo in result.get('todos', [])[:2]:  # 最初の2件のみ表示
            print(f"- {todo.get('title')} [{todo.get('priority')}]")
        return result.get('todos', [])
    except Exception as e:
        print(f"Error: {e}")
        return []

def test_get_todo_by_id(todo_id):
    """TODO詳細取得テスト"""
    print(f"\n=== Get TODO by ID ({todo_id[:8]}...) ===")
    try:
        response = requests.get(f"{BASE_URL}/todos/{todo_id}")
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Title: {result.get('title')}")
            print(f"Priority: {result.get('priority')}")
        else:
            print(f"Error: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

def test_update_todo(todo_id):
    """TODO更新テスト"""
    print(f"\n=== Update TODO ({todo_id[:8]}...) ===")
    update_data = {
        "title": "APIテスト用TODO（更新済み）",
        "description": "ローカルAPIの更新テスト",
        "priority": "medium",
        "completed": True
    }
    
    try:
        response = requests.put(
            f"{BASE_URL}/todos/{todo_id}",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print(f"Updated Title: {result.get('title')}")
            print(f"Completed: {result.get('completed')}")
        else:
            print(f"Error: {response.json()}")
    except Exception as e:
        print(f"Error: {e}")

def test_filter_todos():
    """フィルタリングテスト"""
    print("\n=== Filter TODOs (completed=false, priority=high) ===")
    try:
        params = {
            "completed": "false",
            "priority": "high",
            "sort": "created_at",
            "order": "desc"
        }
        response = requests.get(f"{BASE_URL}/todos", params=params)
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Filtered Count: {result.get('count', 0)}")
        for todo in result.get('todos', []):
            print(f"- {todo.get('title')} [{todo.get('priority')}] Completed: {todo.get('completed')}")
    except Exception as e:
        print(f"Error: {e}")

def test_delete_todo(todo_id):
    """TODO削除テスト"""
    print(f"\n=== Delete TODO ({todo_id[:8]}...) ===")
    try:
        response = requests.delete(f"{BASE_URL}/todos/{todo_id}")
        print(f"Status: {response.status_code}")
        result = response.json()
        print(f"Response: {result.get('message', 'No message')}")
    except Exception as e:
        print(f"Error: {e}")

def main():
    print("Local TODO API Test")
    print("===================")
    
    # ヘルスチェック
    if not test_health():
        print("API server is not running. Please start the local server first.")
        return
    
    # TODO作成
    created_id = test_create_todo()
    
    # 少し待機
    time.sleep(1)
    
    # TODO一覧取得
    todos = test_get_todos()
    
    # 詳細取得（作成したTODOまたは既存の最初のTODO）
    test_id = created_id if created_id else (todos[0]['id'] if todos else None)
    if test_id:
        test_get_todo_by_id(test_id)
        test_update_todo(test_id)
    
    # フィルタリングテスト
    test_filter_todos()
    
    # 削除テスト（作成したTODOのみ削除）
    if created_id:
        test_delete_todo(created_id)
    
    print("\n=== Test Completed ===")

if __name__ == "__main__":
    main()