import { useState, useEffect, useCallback } from 'react';
import { authFetch } from './auth';
import RecipeResult from './RecipeResult';

export default function RecipeHistory({ onLogout }) {
  const [mode, setMode] = useState('all'); // 'all' | 'favorite'
  const [recipes, setRecipes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selected, setSelected] = useState(null);

  const load = useCallback(async (nextMode) => {
    setLoading(true);
    setError('');
    try {
      const url = nextMode === 'favorite'
        ? '/api/recipes/?favorite=1'
        : '/api/recipes/';
      const res = await authFetch(url);
      if (res.status === 401) { onLogout?.(); return; }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || JSON.stringify(data));
      setRecipes(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }, [onLogout]);

  useEffect(() => { load(mode); }, [mode, load]);

  const openRecipe = async (id) => {
    setError('');
    try {
      const res = await authFetch(`/api/recipes/${id}/`);
      if (res.status === 401) { onLogout?.(); return; }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || JSON.stringify(data));
      setSelected(data);
    } catch (err) {
      setError(err.message);
    }
  };

  if (selected) {
    return (
      <RecipeResult
        recipe={selected}
        onLogout={onLogout}
        onBackToList={() => setSelected(null)}
      />
    );
  }

  return (
    <div>
      <h2>История рецептов</h2>

      <div style={{ display: 'flex', gap: '8px', marginBottom: '16px' }}>
        <button
          onClick={() => setMode('all')}
          style={{
            padding: '8px 16px', cursor: 'pointer',
            backgroundColor: mode === 'all' ? '#007bff' : '#f0f0f0',
            color: mode === 'all' ? 'white' : 'black',
            border: 'none', borderRadius: '4px',
          }}
        >
          Все
        </button>
        <button
          onClick={() => setMode('favorite')}
          style={{
            padding: '8px 16px', cursor: 'pointer',
            backgroundColor: mode === 'favorite' ? '#007bff' : '#f0f0f0',
            color: mode === 'favorite' ? 'white' : 'black',
            border: 'none', borderRadius: '4px',
          }}
        >
          Избранное
        </button>
      </div>

      {error && <p style={{ color: 'red' }}>{error}</p>}

      {loading ? (
        <div>Загрузка истории...</div>
      ) : recipes.length === 0 ? (
        <p>
          {mode === 'favorite'
            ? 'В избранном пока пусто.'
            : 'Истории пока нет — сгенерируйте рецепт.'}
        </p>
      ) : (
        <table border="1" cellPadding="8" cellSpacing="0" style={{ borderCollapse: 'collapse', width: '100%' }}>
          <thead style={{ backgroundColor: '#f0f0f0' }}>
            <tr>
              <th>Название</th>
              <th>Дата</th>
              <th>Избранное</th>
              <th>Оценка</th>
            </tr>
          </thead>
          <tbody>
            {recipes.map((r) => (
              <tr
                key={r.id}
                onClick={() => openRecipe(r.id)}
                style={{ cursor: 'pointer' }}
              >
                <td>{r.title}</td>
                <td>{new Date(r.created_at).toLocaleString()}</td>
                <td>{r.is_favorite ? '★' : '—'}</td>
                <td>
                  {r.reaction === 'like' ? '👍' : r.reaction === 'dislike' ? '👎' : '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}