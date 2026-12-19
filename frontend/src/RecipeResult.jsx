import { useState } from 'react';
import { authFetch } from './auth';

const ALLERGEN_LABELS = {
  gluten: 'Глютен',
  milk: 'Молоко',
  eggs: 'Яйца',
  fish: 'Рыба',
  crustaceans: 'Ракообразные',
  nuts: 'Орехи',
  peanuts: 'Арахис',
  soy: 'Соя',
  sesame: 'Кунжут',
};

const DISH_TYPE_LABELS = {
  soup: 'Суп', salad: 'Салат', main: 'Горячее', side: 'Гарнир',
  breakfast: 'Блюдо на завтрак', dessert: 'Десерт', snack: 'Закуска', drink: 'Напиток',
};

const UNIT_LABELS = { g: 'г', ml: 'мл', pcs: 'шт' };

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export default function RecipeResult({ recipe, onLogout, onRegenerate, onBackToList }) {
  const [current, setCurrent] = useState(recipe);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');

  if (!current) return null;

  const payload = current.payload || {};
  const id = current.id;

  const patch = async (body) => {
    setError('');
    try {
      const res = await authFetch(`/api/recipes/${id}/`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
      if (res.status === 401) { onLogout?.(); return; }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || JSON.stringify(data));
      setCurrent(data);
    } catch (err) {
      setError(err.message);
    }
  };

  const toggleFavorite = () => patch({ is_favorite: !current.is_favorite });

  const setReaction = (value) => {
    // Повторное нажатие на выбранную оценку снимает её.
    const next = current.reaction === value ? '' : value;
    patch({ reaction: next });
  };

  const download = async (kind) => {
    setBusy(kind);
    setError('');
    try {
      const res = await authFetch(`/api/recipes/${id}/export.${kind}`);
      if (res.status === 401) { onLogout?.(); return; }
      if (!res.ok) {
        let detail = 'Ошибка экспорта';
        try { detail = (await res.json()).detail || detail; } catch { /* ignore */ }
        throw new Error(detail);
      }
      const blob = await res.blob();
      downloadBlob(blob, `recipe-${id}.${kind}`);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy('');
    }
  };

  const ingredients = payload.ingredients || [];
  const steps = payload.steps || [];
  const nutrition = payload.nutrition_per_serving || {};
  const allergens = payload.allergens || [];

  return (
    <div style={{ border: '1px solid #ddd', borderRadius: '6px', padding: '16px', marginTop: '16px' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: '10px' }}>
        <div>
          <h3 style={{ margin: 0 }}>{payload.title || current.title}</h3>
          {current.source === 'stub' && (
            <span style={{
              display: 'inline-block', marginTop: '4px', padding: '2px 8px',
              fontSize: '12px', borderRadius: '10px', backgroundColor: '#fff3cd', color: '#856404',
            }}>
              Черновик (заглушка без модели)
            </span>
          )}
        </div>
        {onBackToList && (
          <button onClick={onBackToList} style={{ padding: '6px 12px', cursor: 'pointer' }}>
            ← К списку
          </button>
        )}
      </div>

      {error && <p style={{ color: 'red' }}>{error}</p>}

      <p style={{ color: '#555', fontSize: '14px' }}>
        Порций: {payload.servings ?? '—'}
        {payload.dish_type && ` · ${DISH_TYPE_LABELS[payload.dish_type] || payload.dish_type}`}
        {payload.meal && ` · ${payload.meal}`}
        {payload.method && ` · способ: ${payload.method}`}
        {payload.difficulty && ` · сложность: ${payload.difficulty}`}
        {payload.cuisine && ` · кухня: ${payload.cuisine}`}
      </p>

      <h4>Ингредиенты</h4>
      <ul>
        {ingredients.map((ing) => (
          <li key={`${ing.product_id}-${ing.unit}`}>
            {ing.name} — {ing.quantity} {UNIT_LABELS[ing.unit] || ing.unit}
          </li>
        ))}
      </ul>

      <h4>Шаги</h4>
      <ol>
        {steps.map((s) => (
          <li key={s.order}>{s.text}</li>
        ))}
      </ol>

      <h4>КБЖУ на порцию</h4>
      <p>
        Калории: {nutrition.calories ?? 0} ккал · Белки: {nutrition.protein ?? 0} г · Жиры: {nutrition.fat ?? 0} г · Углеводы: {nutrition.carbs ?? 0} г
      </p>

      <h4>Аллергены</h4>
      <p>
        {allergens.length === 0
          ? 'нет'
          : allergens.map((code) => ALLERGEN_LABELS[code] || code).join(', ')}
      </p>

      {payload.notes && <p style={{ color: '#666', fontSize: '13px' }}>{payload.notes}</p>}

      <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', marginTop: '16px' }}>
        <button onClick={toggleFavorite} style={{ padding: '8px 12px', cursor: 'pointer' }}>
          {current.is_favorite ? '★ Убрать из избранного' : '☆ В избранное'}
        </button>
        <button
          onClick={() => setReaction('like')}
          style={{
            padding: '8px 12px', cursor: 'pointer',
            backgroundColor: current.reaction === 'like' ? '#d4edda' : '#f0f0f0',
          }}
        >
          👍 Нравится
        </button>
        <button
          onClick={() => setReaction('dislike')}
          style={{
            padding: '8px 12px', cursor: 'pointer',
            backgroundColor: current.reaction === 'dislike' ? '#f8d7da' : '#f0f0f0',
          }}
        >
          👎 Не нравится
        </button>
        <button onClick={() => download('txt')} disabled={busy === 'txt'} style={{ padding: '8px 12px', cursor: 'pointer' }}>
          {busy === 'txt' ? 'Готовим TXT…' : 'Скачать TXT'}
        </button>
        <button onClick={() => download('pdf')} disabled={busy === 'pdf'} style={{ padding: '8px 12px', cursor: 'pointer' }}>
          {busy === 'pdf' ? 'Готовим PDF…' : 'Скачать PDF'}
        </button>
        {onRegenerate && (
          <button onClick={onRegenerate} style={{ padding: '8px 12px', cursor: 'pointer' }}>
            Сгенерировать ещё
          </button>
        )}
      </div>
    </div>
  );
}