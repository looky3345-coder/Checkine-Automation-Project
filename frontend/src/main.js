import { createApp } from 'vue'
import App from './App.vue'
import router from './router' // 👈 1. 라우터 파일 불러오기 (index.js는 생략 가능)
import './assets/main.css'
const app = createApp(App)

app.use(router) // 👈 2. Vue 앱에 라우터 장착하기!

app.mount('#app')