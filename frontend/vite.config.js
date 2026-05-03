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
    allowedHosts: true // 외부 호스트명 접근 허용 (Vite 5.x 이상)
  }
})
