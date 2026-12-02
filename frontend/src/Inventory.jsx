import { useState, useEffect } from 'react';
import { getToken } from './auth';

export default function Inventory() {
  const [inventory, setInventory] = useState([]);
  const [products, setProducts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Состояние для формы добавления
  const [selectedProduct, setSelectedProduct] = useState('');
  const [quantity, setQuantity] = useState(100);
  const [unit, setUnit] = useState('g');

  const token = getToken();
  const headers = {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  };

  // Загрузка данных при монтировании
  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    setLoading(true);
    try {
      // Загружаем инвентарь и справочник продуктов параллельно
      const [invRes, prodRes] = await Promise.all([
        fetch('/api/inventory/', { headers }),
        fetch('/api/products/', { headers })
      ]);

      if (invRes.status === 401 || prodRes.status === 401) throw new Error('Сессия истекла');
      
      const invData = await invRes.json();
      const prodData = await prodRes.json();
      
      setInventory(invData);
      setProducts(prodData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async (e) => {
    e.preventDefault();
    if (!selectedProduct) return;
    setError('');

    try {
      const response = await fetch('/api/inventory/', {
        method: 'POST',
        headers,
        body: JSON.stringify({
          product: parseInt(selectedProduct),
          quantity: parseFloat(quantity),
          unit
        })
      });

      if (!response.ok) {
        const errData = await response.json();
        throw new Error(JSON.stringify(errData));
      }

      // После успешного добавления обновляем список
      fetchData();
      setSelectedProduct(''); // Сбрасываем выбор
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Удалить этот продукт из инвентаря?')) return;
    try {
      await fetch(`/api/inventory/${id}/`, { method: 'DELETE', headers });
      fetchData(); // Обновляем список
    } catch (err) {
      setError(err.message);
    }
  };

  if (loading) return <div>Загрузка инвентаря...</div>;

  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif', maxWidth: '800px', margin: '0 auto' }}>
      <h2>Мой инвентарь</h2>
      {error && <p style={{ color: 'red' }}>{error}</p>}

      {/* Форма добавления */}
      <form onSubmit={handleAdd} style={{ display: 'flex', gap: '10px', marginBottom: '20px', flexWrap: 'wrap' }}>
        <select 
          value={selectedProduct} 
          onChange={e => setSelectedProduct(e.target.value)} 
          required
          style={{ padding: '8px', flex: '1 1 200px' }}
        >
          <option value="">Выберите продукт...</option>
          {products.map(p => (
            <option key={p.id} value={p.id}>{p.name}</option>
          ))}
        </select>
        
        <input 
          type="number" 
          min="1" 
          step="0.1"
          value={quantity} 
          onChange={e => setQuantity(e.target.value)} 
          required
          style={{ padding: '8px', width: '80px' }}
        />
        
        <select value={unit} onChange={e => setUnit(e.target.value)} style={{ padding: '8px' }}>
          <option value="g">г</option>
          <option value="ml">мл</option>
          <option value="pcs">шт</option>
        </select>

        <button type="submit" style={{ padding: '8px 16px', cursor: 'pointer', backgroundColor: '#28a745', color: 'white', border: 'none', borderRadius: '4px' }}>
          Добавить
        </button>
      </form>

      {/* Список инвентаря */}
      {inventory.length === 0 ? (
        <p>Инвентарь пуст — добавьте продукты.</p>
      ) : (
        <table border="1" cellPadding="8" cellSpacing="0" style={{ borderCollapse: 'collapse', width: '100%' }}>
          <thead style={{ backgroundColor: '#f0f0f0' }}>
            <tr>
              <th>Название</th>
              <th>Категория</th>
              <th>Количество</th>
              <th>Действия</th>
            </tr>
          </thead>
          <tbody>
            {inventory.map(item => (
              <tr key={item.id}>
                <td>{item.product_name}</td>
                <td>{item.product_category}</td>
                <td>{item.quantity} {item.unit === 'g' ? 'г' : item.unit === 'ml' ? 'мл' : 'шт'}</td>
                <td>
                  <button onClick={() => handleDelete(item.id)} style={{ color: 'red', cursor: 'pointer', background: 'none', border: 'none', textDecoration: 'underline' }}>
                    Удалить
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}