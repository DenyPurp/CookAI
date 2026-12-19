import { useState, useEffect } from 'react';
import { authFetch } from './auth';
import RecipeResult from './RecipeResult';

const DISH_TYPES = [
  { value: '', label: 'Не важно' },
  { value: 'soup', label: 'Суп' },
  { value: 'salad', label: 'Салат' },
  { value: 'main', label: 'Горячее' },
  { value: 'side', label: 'Гарнир' },
  { value: 'breakfast', label: 'Блюдо на завтрак' },
  { value: 'dessert', label: 'Десерт' },
  { value: 'snack', label: 'Закуска' },
  { value: 'drink', label: 'Напиток' },
];

const MEALS = [
  { value: '', label: 'Не важно' },
  { value: 'breakfast', label: 'Завтрак' },
  { value: 'lunch', label: 'Обед' },
  { value: 'dinner', label: 'Ужин' },
  { value: 'snack', label: 'Перекус' },
];

const METHODS = [
  { value: '', label: 'Не важно' },
  { value: 'boil', label: 'Варка' },
  { value: 'fry', label: 'Жарка' },
  { value: 'bake', label: 'Запекание' },
  { value: 'stew', label: 'Тушение' },
  { value: 'steam', label: 'На пару' },
  { value: 'raw', label: 'Без готовки' },
  { value: 'mix', label: 'Смешать' },
];

const DIFFICULTIES = [
  { value: '', label: 'Не важно' },
  { value: 'easy', label: 'Легко' },
  { value: 'medium', label: 'Средне' },
  { value: 'hard', label: 'Сложно' },
];

const BUDGETS = [
  { value: '', label: 'Не важно' },
  { value: 'low', label: 'Низкий' },
  { value: 'medium', label: 'Средний' },
  { value: 'high', label: 'Высокий' },
];

const CUISINES = [
  { value: '', label: 'Любая' },
  { value: 'russian', label: 'Русская' },
  { value: 'italian', label: 'Итальянская' },
  { value: 'asian', label: 'Азиатская' },
  { value: 'georgian', label: 'Грузинская' },
  { value: 'mediterranean', label: 'Средиземноморская' },
  { value: 'any', label: 'Любая (any)' },
];

const DIETS = [
  { value: '', label: 'Не важно' },
  { value: 'none', label: 'Обычная' },
  { value: 'vegetarian', label: 'Вегетарианская' },
  { value: 'vegan', label: 'Веганская' },
  { value: 'gluten_free', label: 'Без глютена' },
  { value: 'lactose_free', label: 'Без лактозы' },
];

const APPLIANCES = [
  { value: 'stove', label: 'Плита' },
  { value: 'oven', label: 'Духовка' },
  { value: 'microwave', label: 'Микроволновка' },
  { value: 'blender', label: 'Блендер' },
  { value: 'multicooker', label: 'Мультиварка' },
  { value: 'kettle', label: 'Чайник' },
  { value: 'none', label: 'Без приборов' },
];

const ALLERGENS = [
  { value: 'gluten', label: 'Глютен' },
  { value: 'milk', label: 'Молоко' },
  { value: 'eggs', label: 'Яйца' },
  { value: 'fish', label: 'Рыба' },
  { value: 'crustaceans', label: 'Ракообразные' },
  { value: 'nuts', label: 'Орехи' },
  { value: 'peanuts', label: 'Арахис' },
  { value: 'soy', label: 'Соя' },
  { value: 'sesame', label: 'Кунжут' },
];

const UNIT_LABELS = { g: 'г', ml: 'мл', pcs: 'шт' };

export default function RecipeGenerate({ onLogout }) {
  const [inventory, setInventory] = useState([]);
  const [catalog, setCatalog] = useState([]);
  const [catalogSearch, setCatalogSearch] = useState('');
  const [loadingInventory, setLoadingInventory] = useState(true);

  // Поля формы
  const [dishType, setDishType] = useState('');
  const [meal, setMeal] = useState('');
  const [method, setMethod] = useState('');
  const [appliances, setAppliances] = useState([]);
  const [servings, setServings] = useState(2);
  const [difficulty, setDifficulty] = useState('');
  const [budget, setBudget] = useState('');
  const [cuisine, setCuisine] = useState('');
  const [diet, setDiet] = useState('');
  const [allergens, setAllergens] = useState([]);
  const [excludeIds, setExcludeIds] = useState([]);
  const [goalCalories, setGoalCalories] = useState('');
  const [goalProtein, setGoalProtein] = useState('');
  const [goalFat, setGoalFat] = useState('');
  const [goalCarbs, setGoalCarbs] = useState('');

  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  useEffect(() => {
    const load = async () => {
      try {
        const res = await authFetch('/api/inventory/');
        if (res.status === 401) { onLogout?.(); return; }
        const data = await res.json();
        setInventory(Array.isArray(data) ? data : []);

        const catalogRes = await authFetch('/api/products/');
        if (catalogRes.status === 401) { onLogout?.(); return; }
        const catalogData = await catalogRes.json();
        setCatalog(Array.isArray(catalogData) ? catalogData : []);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoadingInventory(false);
      }
    };
    load();
  }, [onLogout]);

  const toggleInArray = (arr, setArr, value) => {
    setArr(arr.includes(value) ? arr.filter((v) => v !== value) : [...arr, value]);
  };

  const toggleAppliance = (value) => {
    if (value === 'none') {
      // «Без приборов» несовместим с остальными — снимаем остальные.
      setAppliances(appliances.includes('none') ? [] : ['none']);
      return;
    }
    // При выборе любого прибора снимаем none.
    const withoutNone = appliances.filter((a) => a !== 'none');
    toggleInArray(withoutNone, setAppliances, value);
  };

  const buildFilters = () => {
    const f = {};
    if (dishType) f.dish_type = dishType;
    if (meal) f.meal = meal;
    if (method) f.method = method;
    if (appliances.length) f.appliances = appliances;
    if (servings) f.servings = Number(servings);
    if (difficulty) f.difficulty = difficulty;
    if (budget) f.budget = budget;
    if (cuisine) f.cuisine = cuisine;
    if (diet) f.diet = diet;
    if (allergens.length) f.allergens = allergens;
    if (excludeIds.length) f.exclude_product_ids = excludeIds;

    const goal = {};
    if (goalCalories !== '') goal.calories = Number(goalCalories);
    if (goalProtein !== '') goal.protein = Number(goalProtein);
    if (goalFat !== '') goal.fat = Number(goalFat);
    if (goalCarbs !== '') goal.carbs = Number(goalCarbs);
    if (Object.keys(goal).length) f.kbju_goal = goal;

    return f;
  };

  const handleGenerate = async () => {
    setGenerating(true);
    setError('');
    try {
      const res = await authFetch('/api/recipes/generate/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(buildFilters()),
      });
      if (res.status === 401) { onLogout?.(); return; }
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || JSON.stringify(data));
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setGenerating(false);
    }
  };

  if (loadingInventory) return <div>Загрузка инвентаря...</div>;

  const inventoryEmpty = inventory.length === 0;

  return (
    <div>
      <h2>Рецепт</h2>

      {inventoryEmpty && (
        <p style={{ color: '#856404', backgroundColor: '#fff3cd', padding: '8px', borderRadius: '4px' }}>
          Сначала добавьте продукты в инвентарь — на вкладке «Мой инвентарь».
        </p>
      )}

      {error && <p style={{ color: 'red' }}>{error}</p>}

      <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', maxWidth: '600px' }}>
        <label>
          Тип блюда:{' '}
          <select value={dishType} onChange={(e) => setDishType(e.target.value)}>
            {DISH_TYPES.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Приём пищи:{' '}
          <select value={meal} onChange={(e) => setMeal(e.target.value)}>
            {MEALS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Способ:{' '}
          <select value={method} onChange={(e) => setMethod(e.target.value)}>
            {METHODS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Сложность:{' '}
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
            {DIFFICULTIES.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Бюджет:{' '}
          <select value={budget} onChange={(e) => setBudget(e.target.value)}>
            {BUDGETS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Кухня:{' '}
          <select value={cuisine} onChange={(e) => setCuisine(e.target.value)}>
            {CUISINES.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Диета:{' '}
          <select value={diet} onChange={(e) => setDiet(e.target.value)}>
            {DIETS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </select>
        </label>

        <label>
          Порции:{' '}
          <input
            type="number" min="1" max="12"
            value={servings}
            onChange={(e) => setServings(e.target.value)}
            style={{ width: '80px' }}
          />
        </label>

        <fieldset>
          <legend>Приборы</legend>
          {APPLIANCES.map((a) => (
            <label key={a.value} style={{ marginRight: '12px' }}>
              <input
                type="checkbox"
                checked={appliances.includes(a.value)}
                onChange={() => toggleAppliance(a.value)}
              />{' '}
              {a.label}
            </label>
          ))}
        </fieldset>

        <fieldset>
          <legend>Аллергены (чего быть не должно)</legend>
          {ALLERGENS.map((a) => (
            <label key={a.value} style={{ marginRight: '12px' }}>
              <input
                type="checkbox"
                checked={allergens.includes(a.value)}
                onChange={() => toggleInArray(allergens, setAllergens, a.value)}
              />{' '}
              {a.label}
            </label>
          ))}
        </fieldset>

        <fieldset>
          <legend>Исключить продукты</legend>
          <p style={{ fontSize: '13px', color: '#666', marginTop: 0 }}>
            Можно исключить продукты из инвентаря и из справочника.
          </p>
          {inventoryEmpty ? (
            <p style={{ fontSize: '13px', color: '#666' }}>Инвентарь пуст.</p>
          ) : (
            inventory.map((item) => (
              <label key={item.id} style={{ display: 'block' }}>
                <input
                  type="checkbox"
                  checked={excludeIds.includes(item.product)}
                  onChange={() => toggleInArray(excludeIds, setExcludeIds, item.product)}
                />{' '}
                {item.product_name} ({item.quantity} {UNIT_LABELS[item.unit] || item.unit})
              </label>
            ))
          )}

          <label style={{ display: 'block', marginTop: '10px' }}>
            Поиск по справочнику:{' '}
            <input
              type="text"
              value={catalogSearch}
              onChange={(e) => setCatalogSearch(e.target.value)}
              placeholder="Название продукта"
              style={{ width: '220px' }}
            />
          </label>
          {catalogSearch.trim() && (
            <div style={{ maxHeight: '160px', overflowY: 'auto', marginTop: '6px' }}>
              {catalog
                .filter((product) =>
                  product.name.toLowerCase().includes(catalogSearch.trim().toLowerCase())
                )
                .filter((product) => !inventory.some((item) => item.product === product.id))
                .map((product) => (
                  <label key={product.id} style={{ display: 'block' }}>
                    <input
                      type="checkbox"
                      checked={excludeIds.includes(product.id)}
                      onChange={() => toggleInArray(excludeIds, setExcludeIds, product.id)}
                    />{' '}
                    {product.name}
                  </label>
                ))}
            </div>
          )}
          {excludeIds
            .filter((id) => !inventory.some((item) => item.product === id))
            .map((id) => {
              const product = catalog.find((p) => p.id === id);
              return (
                <label key={`catalog-${id}`} style={{ display: 'block' }}>
                  <input
                    type="checkbox"
                    checked
                    onChange={() => toggleInArray(excludeIds, setExcludeIds, id)}
                  />{' '}
                  {product ? product.name : `Продукт #${id}`} (из справочника)
                </label>
              );
            })}
        </fieldset>

        <fieldset>
          <legend>Цель КБЖУ на порцию (необязательно)</legend>
          <label>Калории: <input type="number" min="0" value={goalCalories} onChange={(e) => setGoalCalories(e.target.value)} style={{ width: '80px' }} /></label>{' '}
          <label>Белки: <input type="number" min="0" value={goalProtein} onChange={(e) => setGoalProtein(e.target.value)} style={{ width: '80px' }} /></label>{' '}
          <label>Жиры: <input type="number" min="0" value={goalFat} onChange={(e) => setGoalFat(e.target.value)} style={{ width: '80px' }} /></label>{' '}
          <label>Углеводы: <input type="number" min="0" value={goalCarbs} onChange={(e) => setGoalCarbs(e.target.value)} style={{ width: '80px' }} /></label>
        </fieldset>

        <button
          onClick={handleGenerate}
          disabled={generating || inventoryEmpty}
          style={{
            padding: '10px 20px', cursor: generating || inventoryEmpty ? 'not-allowed' : 'pointer',
            backgroundColor: generating || inventoryEmpty ? '#ccc' : '#007bff',
            color: 'white', border: 'none', borderRadius: '4px', alignSelf: 'flex-start',
          }}
        >
          {generating ? 'Собираем рецепт…' : 'Сгенерировать'}
        </button>
      </div>

      {result && (
        <RecipeResult
          recipe={result}
          onLogout={onLogout}
          onRegenerate={() => { setResult(null); setError(''); }}
        />
      )}
    </div>
  );
}