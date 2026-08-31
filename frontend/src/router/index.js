import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/Home.vue'
import ResetPasswordView from '../views/ResetPassword.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/reset-password',
      name: 'reset-password',
      component: ResetPasswordView
    }
  ]
})

// 기존의 router.beforeEach 부분은 완전히 삭제합니다. 
// 이제 라우터가 아닌, HomeView 컴포넌트가 Pinia 상태를 보고 화면을 직접 통제합니다.

export default router