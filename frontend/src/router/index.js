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
router.beforeEach((to, from, next) => {
  // 1. sessionStorage에서 토큰(열쇠)을 꺼내봅니다.
  const token = sessionStorage.getItem('token');
  
  // 2. 가려는 곳(to)이 로그인 페이지가 '아닌데', 토큰이 '없다면'?
  if (to.name !== 'login' && !token) {
    alert('로그인이 필요한 서비스입니다.');
    next({ name: 'login' }); // 로그인 페이지로 강제로 쫓아냄!
  } else {
    next(); // 무사 통과!
  }
});

export default router