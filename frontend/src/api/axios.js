import axios from 'axios';

const instance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL, // 여기서 딱 한 번 설정!
  headers: { 'Bypass-Tunnel-Reminder': 'true' }
});

export default instance;