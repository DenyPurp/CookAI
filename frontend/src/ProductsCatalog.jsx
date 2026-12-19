import { useState, useEffect } from 'react';
import { getToken } from './auth';

export default function ProductsCatalog() {
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  
  // Состояния для фильтров
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');

  // Загрузка продуктов при монтировании
  useEffect(() => {
    fetch('/api/products/', {
      headers: { 'Authorization': `Bearer ${getToken()}` }
    })
      .then(res => {
        if (res.status === 401) throw new Error('Сессия истекла');
        return res.json();
      })
      .then(data => {
        if (Array.isArray(data)) {
          setProducts(data);
        } else {
          setError('Ожидался массив продуктов');
        }
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, []);

  // Собираем уникальные категории для селекта (из уже загруженных продуктов)
  const categories = Array.from(new Set(products.map(p => p.category))).map(key => {
    const productWithCategory = products.find(p => p.category === key);
    return { key, display: productWithCategory?.category_display || key };
  });

  // Фильтрация данных "на лету"
  const filteredProducts = products.filter(product => {
    const matchesSearch = product.name.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesCategory = selectedCategory === '' || product.category === selectedCategory;
    return matchesSearch && matchesCategory;
  });

  if (loading) return <div>Загрузка справочника...</div>;
  if (error) return <div style={{ color: 'red' }}>Ошибка: {error}</div>;

  return (
    <div>
      <h2>Справочник продуктов</h2>
      
      {/* Панель фильтров */}
      <div style={{ display: 'flex', gap: '10px', marginBottom: '20px' }}>
        <input 
          type="text" 
          placeholder="Поиск по названию..." 
          value={searchQuery}
          onChange={e => setSearchQuery(e.target.value)}
          style={{ padding: '8px', flex: '1 1 200px', maxWidth: '300px' }}
        />
        
        <select 
          value={selectedCategory} 
          onChange={e => setSelectedCategory(e.target.value)}
          style={{ padding: '8px', flex: '1 1 200px', maxWidth: '300px' }}
        >
          <option value="">Все категории</option>
          {categories.map(cat => (
            <option key={cat.key} value={cat.key}>{cat.display}</option>
          ))}
        </select>
      </div>

      {/* Таблица */}
      {products.length === 0 ? (
        <p>Справочник пуст</p>
      ) : filteredProducts.length === 0 ? (
        <p>Ничего не найдено</p>
      ) : (
        <table border="1" cellPadding="8" cellSpacing="0" style={{ borderCollapse: 'collapse', width: '100%', fontSize: '14px' }}>
          <thead style={{ backgroundColor: '#f0f0f0' }}>
            <tr>
              <th>ID</th>
              <th>Название</th>
              <th>Категория</th>
              <th>Ккал</th>
              <th>Белки</th>
              <th>Жиры</th>
              <th>Углеводы</th>
              <th>Аллергены</th>
              <th>Диета</th>
            </tr>
          </thead>
          <tbody>
            {filteredProducts.map(product => (
              <tr key={product.id}>
                <td>{product.id}</td>
                <td>{product.name}</td>
                <td>{product.category_display}</td>
                <td>{product.calories}</td>
                <td>{product.protein}</td>
                <td>{product.fat}</td>
                <td>{product.carbs}</td>
                <td>{product.allergens_display?.join(', ') || '—'}</td>
                <td>
                  {product.is_vegan ? '🌱 Веган' : product.is_vegetarian ? '🥗 Вегетарианец' : '🍖 Всеядный'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p style={{ marginTop: '10px', fontSize: '12px', color: '#666' }}>
        Показано: {filteredProducts.length} из {products.length}
      </p>
    </div>
  );
}