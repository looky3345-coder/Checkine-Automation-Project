// vite.config.js
import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'
import tailwindcss from '@tailwindcss/vite'
import path from 'path'

export default defineConfig({
  plugins: [
    vue(),
    process.env.NODE_ENV !== 'production' && vueDevTools(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
      'vue': path.resolve(__dirname, 'node_modules/vue') 
    },
  },
  build: {
    chunkSizeWarningLimit: 3000,
  },
   server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: [
      'checkine.org', // 이 설정을 안 하면 Vite가 접속을 차단합니다.
      'api.checkine.org'
    ],
    hmr: {
      host: 'checkine.org',
      protocol: 'wss',
      clientPort: 443
    }
  }
})
