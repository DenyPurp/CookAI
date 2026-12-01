import { useState, useEffect } from 'react'
import { getToken, setToken, removeToken } from './auth'

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(!!getToken());
  const [isRegistering, setIsRegistering] = useState(false); // Новое состояние
  
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [email, setEmail] = useState(''); // Для регистрации
  const [products, setProducts] = useState([]);
  const [error, setError] = useState('');
  const [message, setMessage] = useState(''); // Для успешных сообщений

  // Загрузка продуктов
  useEffect(() => {
    if (!isLoggedIn) return;
    fetch('/api/products/', {
      headers: { 'Authorization': `Bearer ${getToken()}` }
    })
      .then(res => {
        if (res.status === 401) { handleLogout(); throw new Error('Сессия истекла'); }
        return res.json();
      })
      .then(data => setProducts(data))
      .catch(err => setError(err.message));
  }, [isLoggedIn]);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError(''); setMessage('');
    try {
      const response = await fetch('/api/token/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });
      if (!response.ok) throw new Error('Неверный логин или пароль');
      const data = await response.json();
      setToken(data.access);
      setIsLoggedIn(true);
    } catch (err) {
      setError(err.message);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError(''); setMessage('');
    try {
      const response = await fetch('/api/register/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password, email })
      });
      
      const data = await response.json();
      if (!response.ok) {
        // Если ошибка валидации (например, логин занят)
        throw new Error(JSON.stringify(data)); 
      }
      
      setMessage('Регистрация успешна! Теперь войдите.');
      setIsRegistering(false); // Переключаем обратно на форму входа
      setUsername(''); setPassword(''); setEmail('');
    } catch (err) {
      setError(err.message);
    }
  };

  const handleLogout = () => {
    removeToken();
    setIsLoggedIn(false);
    setProducts([]);
    setUsername(''); setPassword('');
  };

  // Форма (Вход или Регистрация)
  if (!isLoggedIn) {
    return (
      <div style={{ padding: '20px', maxWidth: '300px', margin: '50px auto', fontFamily: 'sans-serif' }}>
        <h2>{isRegistering ? 'Регистрация в CookAI' : 'Вход в CookAI'}</h2>
        
        {error && <p style={{ color: 'red' }}>{error}</p>}
        {message && <p style={{ color: 'green' }}>{message}</p>}

        <form onSubmit={isRegistering ? handleRegister : handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
          <input type="text" placeholder="Логин" value={username} onChange={e => setUsername(e.target.value)} required />
          
          {isRegistering && (
            <input type="email" placeholder="Email (необязательно)" value={email} onChange={e => setEmail(e.target.value)} />
          )}
          
          <input type="password" placeholder="Пароль" value={password} onChange={e => setPassword(e.target.value)} required />
          
          <button type="submit" style={{ padding: '10px', cursor: 'pointer' }}>
            {isRegistering ? 'Зарегистрироваться' : 'Войти'}
          </button>
        </form>

        <p 
          onClick={() => { setIsRegistering(!isRegistering); setError(''); setMessage(''); }} 
          style={{ cursor: 'pointer', color: 'blue', textDecoration: 'underline', marginTop: '15px' }}
        >
          {isRegistering ? 'Уже есть аккаунт? Войти' : 'Нет аккаунта? Зарегистрироваться'}
        </p>
      </div>
    );
  }

  // Если залогинен — показываем продукты (как в Задаче 5)
  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h1>CookAI - Справочник продуктов</h1>
        <button onClick={handleLogout} style={{ padding: '8px 16px', cursor: 'pointer' }}>Выйти</button>
      </div>
      {error && <p style={{ color: 'red' }}>{error}</p>}
      
      <table border="1" cellPadding="8" cellSpacing="0" style={{ borderCollapse: 'collapse', width: '100%', marginTop: '20px' }}>
        <thead style={{ backgroundColor: '#f0f0f0' }}>
          <tr><th>ID</th><th>Название</th><th>Категория</th><th>Ккал</th></tr>
        </thead>
        <tbody>
          {products.map(product => (
            <tr key={product.id}>
              <td>{product.id}</td><td>{product.name}</td><td>{product.category_display}</td><td>{product.calories}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export default App