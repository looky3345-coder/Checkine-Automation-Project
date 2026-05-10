import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'
import tailwindcss from '@tailwindcss/vite' // 1. 임포트 추가

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url))
    },
  },
  build: {
    chunkSizeWarningLimit: 3000, // 기준을 1000kB (1MB)로 상향 조정
  },
  server: {
    host: true, // 모든 네트워크 인터페이스에서 접근 허용
    strictPort: true,
    allowedHosts: true, // 외부 호스트명 접근 허용 (Vite 5.x 이상)
	proxy: {
      // 브라우저가 '/api'로 요청을 보내면, Vite가 가로챕니다!
      '/api': {
        target: 'http://checkine-backend:8000', // 도커 컴포즈에 적어둔 백엔드 컨테이너 이름
        changeOrigin: true,
        // 만약 FastAPI 백엔드 코드의 진짜 주소가 /api/login이 아니라 그냥 /login 이라면, 
        // 중간에 배달하면서 /api 글자를 떼어내고 백엔드에 전달해 줍니다.
        rewrite: (path) => path.replace(/^\/api/, '/api') 
      }
    }
  }
})
