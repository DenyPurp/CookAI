import { useState, useEffect } from 'react'
import { getToken, setToken, removeToken } from './auth'
import Inventory from './Inventory'
import ProductsCatalog from './ProductsCatalog' // <-- Импорт нового компонента

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(!!getToken());
  const [isRegistering, setIsRegistering] = useState(false);
  const [currentTab, setCurrentTab] = useState('products');
  
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [email, setEmail] = useState('');
  
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');

  // Загрузка продуктов (нужна только для вкладки Инвентарь, 
  // так как справочник теперь грузит данные сам)
  useEffect(() => {
    if (!isLoggedIn) return;
    // Здесь можно оставить пустую логику, если Inventory сам грузит данные,
    // либо оставить проверку токена.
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
      if (!response.ok) throw new Error(JSON.stringify(data));
      
      setMessage('Регистрация успешна! Теперь войдите.');
      setIsRegistering(false);
      setUsername(''); setPassword(''); setEmail('');
    } catch (err) {
      setError(err.message);
    }
  };

  const handleLogout = () => {
    removeToken();
    setIsLoggedIn(false);
    setUsername(''); setPassword('');
    setCurrentTab('products');
  };

  // --- ЭКРАН АВТОРИЗАЦИИ ---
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

  // --- ГЛАВНЫЙ ЭКРАН (ПОСЛЕ ВХОДА) ---
  return (
    <div style={{ padding: '20px', fontFamily: 'sans-serif', maxWidth: '1000px', margin: '0 auto' }}>
      
      {/* Шапка */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderBottom: '2px solid #eee', paddingBottom: '10px' }}>
        <h1>CookAI</h1>
        <button onClick={handleLogout} style={{ padding: '8px 16px', cursor: 'pointer' }}>Выйти</button>
      </div>

      {/* Навигация (Вкладки) */}
      <div style={{ margin: '20px 0', display: 'flex', gap: '10px' }}>
        <button 
          onClick={() => setCurrentTab('products')} 
          style={{ 
            padding: '10px 20px', cursor: 'pointer',
            backgroundColor: currentTab === 'products' ? '#007bff' : '#f0f0f0',
            color: currentTab === 'products' ? 'white' : 'black',
            border: 'none', borderRadius: '4px'
          }}>
          Справочник продуктов
        </button>
        <button 
          onClick={() => setCurrentTab('inventory')} 
          style={{ 
            padding: '10px 20px', cursor: 'pointer',
            backgroundColor: currentTab === 'inventory' ? '#007bff' : '#f0f0f0',
            color: currentTab === 'inventory' ? 'white' : 'black',
            border: 'none', borderRadius: '4px'
          }}>
          Мой инвентарь
        </button>
      </div>

      {/* Контент вкладки */}
      <div style={{ marginTop: '20px' }}>
        {/* Вкладка 1: Справочник */}
        {currentTab === 'products' && <ProductsCatalog />}

        {/* Вкладка 2: Инвентарь */}
        {currentTab === 'inventory' && <Inventory />}
      </div>
    </div>
  )
}

export default App