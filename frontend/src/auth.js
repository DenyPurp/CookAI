// frontend/src/auth.js
const ACCESS_KEY = 'access_token';
const REFRESH_KEY = 'refresh_token';

export const getToken = () => localStorage.getItem(ACCESS_KEY);
export const getRefreshToken = () => localStorage.getItem(REFRESH_KEY);

export const setToken = (access, refresh) => {
  if (access) localStorage.setItem(ACCESS_KEY, access);
  if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
};

export const removeToken = () => {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
};

export async function refreshAccessToken() {
  const refresh = getRefreshToken();
  if (!refresh) return null;

  const response = await fetch('/api/token/refresh/', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });
  if (!response.ok) return null;

  const data = await response.json();
  if (!data.access) return null;
  setToken(data.access, data.refresh);
  return data.access;
}

export async function authFetch(url, options = {}) {
  const headers = new Headers(options.headers || {});
  const access = getToken();
  if (access) headers.set('Authorization', `Bearer ${access}`);

  const response = await fetch(url, { ...options, headers });
  if (response.status !== 401) return response;

  const newAccess = await refreshAccessToken();
  if (!newAccess) return response;

  headers.set('Authorization', `Bearer ${newAccess}`);
  return fetch(url, { ...options, headers });
}
