import axios from 'axios';

console.log("현재 적용된 API 주소:", import.meta.env.VITE_API_BASE_URL);

const instance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  headers: { 'Bypass-Tunnel-Reminder': 'true' }
});

instance.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

let isRefreshing = false;
let pendingQueue = [];

function processPendingQueue(error, token = null) {
  pendingQueue.forEach(({ resolve, reject }) => {
    if (error) reject(error);
    else resolve(token);
  });
  pendingQueue = [];
}

instance.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;

    if (error.response?.status !== 401 || original._retry) {
      return Promise.reject(error);
    }

    const refreshToken = localStorage.getItem('refresh_token');
    if (!refreshToken) {
      // refresh token 없으면 로그아웃
      redirectToLogin();
      return Promise.reject(error);
    }

    if (isRefreshing) {
      // 이미 갱신 중이면 대기열에 추가
      return new Promise((resolve, reject) => {
        pendingQueue.push({ resolve, reject });
      }).then((token) => {
        original.headers.Authorization = `Bearer ${token}`;
        return instance(original);
      });
    }

    original._retry = true;
    isRefreshing = true;

    try {
      const res = await axios.post(
        `${import.meta.env.VITE_API_BASE_URL}/api/auth/refresh`,
        { refresh_token: refreshToken },
        { headers: { 'Bypass-Tunnel-Reminder': 'true' } }
      );

      const { token, refresh_token: newRefresh } = res.data;
      localStorage.setItem('token', token);
      localStorage.setItem('refresh_token', newRefresh);

      // Pinia store도 동기화 (동적 import로 순환 참조 방지)
      import('@/stores/auth').then(({ useAuthStore }) => {
        const authStore = useAuthStore();
        authStore.setTokens(token, newRefresh);
      });

      processPendingQueue(null, token);
      original.headers.Authorization = `Bearer ${token}`;
      return instance(original);
    } catch (refreshError) {
      processPendingQueue(refreshError, null);
      redirectToLogin();
      return Promise.reject(refreshError);
    } finally {
      isRefreshing = false;
    }
  }
);

function redirectToLogin() {
  const savedTheme = localStorage.getItem('theme');
  localStorage.clear();
  if (savedTheme) localStorage.setItem('theme', savedTheme);
  window.location.href = '/login';
}

export default instance;
