import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/Login.vue'
import HomeView from '../views/Home.vue' // ✅ 추가

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      // ✅ 메인 주소('/')로 오면 HomeView를 보여줘!
      path: '/',
      name: 'home',
      component: HomeView
    }
  ]
})

export default router