import { defineStore } from 'pinia'
import { auth } from '@/firebase'; // 💡 파이어베이스 임포트 (경로는 프로젝트에 맞게 수정: 예 '../firebase')
import { signOut } from 'firebase/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    isLoggedIn: localStorage.getItem('user_id') !== null,
    token: localStorage.getItem('token') || null,
    refreshToken: localStorage.getItem('refresh_token') || null,
    userId: localStorage.getItem('user_id') || null,
    userName: localStorage.getItem('user_name') || '사용자',
    userRole: localStorage.getItem('user_role') || 'USER',
    userPicture: localStorage.getItem('user_picture') || null,
    userEmail: localStorage.getItem('user_email') || '이메일 없음',
    loginProvider: localStorage.getItem('login_provider') || 'LOCAL',
    userDept: localStorage.getItem('user_dept') || '미지정 부서',
    userPosition: localStorage.getItem('user_position') || '사원',
    isDarkMode: localStorage.getItem('theme') === 'dark',
  }),
  getters: {
    // 💡 관리자인지 체크하는 간편한 도구
    isAdmin: (state) => state.userRole === 'ADMIN',
  },
  actions: {
    login(userData) {
      this.isLoggedIn = true;
      this.token = userData.token || null;
      this.refreshToken = userData.refresh_token || null;
      this.userId = userData.userId;
      this.userName = userData.userName;
      this.userRole = userData.role || 'USER';
      this.userPicture = userData.picture || null;
      this.userEmail = userData.email || '이메일 없음';
      this.loginProvider = userData.provider || 'LOCAL';
      this.userDept = userData.department || '미지정 부서';
      this.userPosition = userData.position || '사원';
      if (this.token) localStorage.setItem('token', this.token);
      if (this.refreshToken) localStorage.setItem('refresh_token', this.refreshToken);
      localStorage.setItem('user_id', this.userId);
      localStorage.setItem('user_name', this.userName);
      localStorage.setItem('user_role', this.userRole);
      localStorage.setItem('user_email', this.userEmail);
      localStorage.setItem('login_provider', this.loginProvider);
      localStorage.setItem('user_dept', this.userDept);
      localStorage.setItem('user_position', this.userPosition);
      if (this.userPicture) {
        localStorage.setItem('user_picture', this.userPicture);
      }
    },
    setTokens(token, refreshToken) {
      this.token = token;
      this.refreshToken = refreshToken;
      localStorage.setItem('token', token);
      localStorage.setItem('refresh_token', refreshToken);
    },
    logout() {
      this.isLoggedIn = false;
      this.token = null;
      this.refreshToken = null;
      this.userId = null;
      this.userName = '사용자';
      this.userPicture = null;
      this.userEmail = '이메일 없음';
      this.loginProvider = 'LOCAL';
      this.userDept = null;
      this.userPosition = '미지정 부서';
      const savedTheme = localStorage.getItem('theme');
      localStorage.clear();
      if (savedTheme) {
        localStorage.setItem('theme', savedTheme);
      }
    },
    toggleTheme() {
      console.log('💡 스위치 눌림! 현재 상태:', !this.isDarkMode);
      this.isDarkMode = !this.isDarkMode;
      
      if (this.isDarkMode) {
        document.documentElement.classList.add('dark');
        localStorage.setItem('theme', 'dark');
      } else {
        document.documentElement.classList.remove('dark');
        localStorage.setItem('theme', 'light');
      }
    },
    
    // 페이지 새로고침 시 테마를 유지하기 위한 초기화 함수
    initTheme() {
      if (this.isDarkMode || 
          (!('theme' in localStorage) && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
        document.documentElement.classList.add('dark');
        this.isDarkMode = true;
      } else {
        document.documentElement.classList.remove('dark');
        this.isDarkMode = false;
      }
    }
  }
});