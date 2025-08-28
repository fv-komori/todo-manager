import React, { useState } from 'react';
import Layout from './components/Layout';
import TodoList from './components/TodoList';
import TodoForm from './components/TodoForm';
import { useTodos } from './hooks/useTodos';
import './styles/App.css';

function App() {
  const {
    todos,
    loading,
    error,
    fetchTodos,
    createTodo,
    updateTodo,
    deleteTodo,
    toggleTodoComplete
  } = useTodos();

  const [showForm, setShowForm] = useState(false);
  const [editingTodo, setEditingTodo] = useState(null);
  const [formLoading, setFormLoading] = useState(false);

  const handleCreateTodo = () => {
    setEditingTodo(null);
    setShowForm(true);
  };

  const handleEditTodo = (todo) => {
    setEditingTodo(todo);
    setShowForm(true);
  };

  const handleFormSubmit = async (todoData) => {
    setFormLoading(true);
    try {
      if (editingTodo) {
        await updateTodo(editingTodo.id, todoData);
      } else {
        await createTodo(todoData);
      }
      setShowForm(false);
      setEditingTodo(null);
    } catch (error) {
      console.error('Failed to save todo:', error);
    } finally {
      setFormLoading(false);
    }
  };

  const handleFormCancel = () => {
    setShowForm(false);
    setEditingTodo(null);
  };

  const handleFilterChange = (filters) => {
    fetchTodos(filters);
  };

  return (
    <Layout>
      <div className="app">
        {error && (
          <div className="error-banner">
            <p>エラーが発生しました: {error}</p>
          </div>
        )}

        <div className="app-header">
          <h2>TODOリスト</h2>
          <button 
            onClick={handleCreateTodo}
            className="btn btn-primary btn-create"
            disabled={loading}
          >
            + 新しいTODO
          </button>
        </div>

        <TodoList
          todos={todos}
          loading={loading}
          onToggle={toggleTodoComplete}
          onDelete={deleteTodo}
          onEdit={handleEditTodo}
          onFilter={handleFilterChange}
        />

        {showForm && (
          <TodoForm
            todo={editingTodo}
            onSubmit={handleFormSubmit}
            onCancel={handleFormCancel}
            loading={formLoading}
          />
        )}
      </div>
    </Layout>
  );
}

export default App;