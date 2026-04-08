import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/Home.vue' // 메인 뷰 하나만 가져옵니다.

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    }
  ]
})

// 기존의 router.beforeEach 부분은 완전히 삭제합니다. 
// 이제 라우터가 아닌, HomeView 컴포넌트가 Pinia 상태를 보고 화면을 직접 통제합니다.

export default router