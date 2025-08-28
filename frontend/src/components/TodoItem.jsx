import React from 'react';
import { formatDate, isOverdue } from '../utils/dateUtils';
import '../styles/TodoItem.css';

const TodoItem = ({ todo, onToggle, onDelete, onEdit }) => {
  const getPriorityClass = (priority) => {
    switch (priority) {
      case 'high': return 'priority-high';
      case 'medium': return 'priority-medium';
      case 'low': return 'priority-low';
      default: return 'priority-medium';
    }
  };

  const getPriorityLabel = (priority) => {
    switch (priority) {
      case 'high': return '高';
      case 'medium': return '中';
      case 'low': return '低';
      default: return '中';
    }
  };

  const handleToggle = () => {
    onToggle(todo.id);
  };

  const handleDelete = () => {
    if (window.confirm('このTODOを削除しますか？')) {
      onDelete(todo.id);
    }
  };

  const handleEdit = () => {
    onEdit(todo);
  };

  return (
    <div className={`todo-item ${todo.completed ? 'completed' : ''}`}>
      <div className="todo-checkbox">
        <input
          type="checkbox"
          checked={todo.completed}
          onChange={handleToggle}
          className="checkbox"
        />
      </div>
      
      <div className="todo-content">
        <div className="todo-header">
          <h3 className={`todo-title ${todo.completed ? 'line-through' : ''}`}>
            {todo.title}
          </h3>
          <div className="todo-meta">
            <span className={`priority-badge ${getPriorityClass(todo.priority)}`}>
              {getPriorityLabel(todo.priority)}
            </span>
            {todo.due_date && (
              <span className={`due-date ${isOverdue(todo.due_date) && !todo.completed ? 'overdue' : ''}`}>
                期限: {formatDate(todo.due_date)}
              </span>
            )}
          </div>
        </div>
        
        {todo.description && (
          <p className={`todo-description ${todo.completed ? 'line-through' : ''}`}>
            {todo.description}
          </p>
        )}
        
        <div className="todo-actions">
          <button 
            onClick={handleEdit}
            className="btn btn-edit"
          >
            編集
          </button>
          <button 
            onClick={handleDelete}
            className="btn btn-delete"
          >
            削除
          </button>
        </div>
      </div>
    </div>
  );
};

export default TodoItem;