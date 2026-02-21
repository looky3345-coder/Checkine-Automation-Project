import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/Login.vue'
import HomeView from '../views/Home.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/',
      name: 'home',
      component: HomeView
    }
  ]
})
router.beforeEach((to, from, next) => {

  const token = sessionStorage.getItem('token');

  if (to.name !== 'login' && !token) {
    alert('로그인이 필요한 서비스입니다.');
    next({ name: 'login' }); // 로그인 페이지로 강제 이동
  } else {
    next(); // 로그인 시 통과
  }
});

export default router