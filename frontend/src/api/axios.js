import axios from 'axios';

// 빌드된 파일에 어떤 주소가 박혔는지 눈으로 확인하는 가장 확실한 방법!
console.log("현재 적용된 API 주소:", import.meta.env.VITE_API_BASE_URL);

const instance = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  headers: { 'Bypass-Tunnel-Reminder': 'true' }
});

export default instance;