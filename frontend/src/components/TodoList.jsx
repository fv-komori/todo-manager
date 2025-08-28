import React, { useState } from 'react';
import TodoItem from './TodoItem';
import '../styles/TodoList.css';

const TodoList = ({ todos, loading, onToggle, onDelete, onEdit, onFilter }) => {
  const [filterCompleted, setFilterCompleted] = useState('all');
  const [filterPriority, setFilterPriority] = useState('all');
  const [sortBy, setSortBy] = useState('created_at');
  const [sortOrder, setSortOrder] = useState('desc');

  const handleFilterChange = () => {
    const filters = {};
    
    if (filterCompleted !== 'all') {
      filters.completed = filterCompleted;
    }
    
    if (filterPriority !== 'all') {
      filters.priority = filterPriority;
    }
    
    filters.sort = sortBy;
    filters.order = sortOrder;
    
    onFilter(filters);
  };

  React.useEffect(() => {
    handleFilterChange();
  }, [filterCompleted, filterPriority, sortBy, sortOrder]);

  if (loading) {
    return <div className="loading">読み込み中...</div>;
  }

  return (
    <div className="todo-list">
      <div className="todo-filters">
        <div className="filter-group">
          <label>状態:</label>
          <select 
            value={filterCompleted} 
            onChange={(e) => setFilterCompleted(e.target.value)}
            className="filter-select"
          >
            <option value="all">すべて</option>
            <option value="false">未完了</option>
            <option value="true">完了済み</option>
          </select>
        </div>

        <div className="filter-group">
          <label>優先度:</label>
          <select 
            value={filterPriority} 
            onChange={(e) => setFilterPriority(e.target.value)}
            className="filter-select"
          >
            <option value="all">すべて</option>
            <option value="high">高</option>
            <option value="medium">中</option>
            <option value="low">低</option>
          </select>
        </div>

        <div className="filter-group">
          <label>ソート:</label>
          <select 
            value={sortBy} 
            onChange={(e) => setSortBy(e.target.value)}
            className="filter-select"
          >
            <option value="created_at">作成日時</option>
            <option value="due_date">期限</option>
            <option value="priority">優先度</option>
          </select>
        </div>

        <div className="filter-group">
          <label>順序:</label>
          <select 
            value={sortOrder} 
            onChange={(e) => setSortOrder(e.target.value)}
            className="filter-select"
          >
            <option value="desc">降順</option>
            <option value="asc">昇順</option>
          </select>
        </div>
      </div>

      <div className="todo-count">
        {todos.length > 0 ? `${todos.length}件のTODO` : 'TODOはありません'}
      </div>

      {todos.length === 0 ? (
        <div className="empty-state">
          <p>該当するTODOが見つかりません</p>
          <p>新しいTODOを作成してみましょう</p>
        </div>
      ) : (
        <div className="todo-items">
          {todos.map(todo => (
            <TodoItem
              key={todo.id}
              todo={todo}
              onToggle={onToggle}
              onDelete={onDelete}
              onEdit={onEdit}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default TodoList;