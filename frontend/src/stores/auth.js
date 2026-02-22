import { defineStore } from 'pinia'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    // localStorage가 비어있을 경우를 대비해 기본값 설정
    userName: localStorage.getItem('userName') || '',
    userEmail: localStorage.getItem('userEmail') || '',
    userPicture: localStorage.getItem('userPicture') || '',
    isLoggedIn: !!localStorage.getItem('userName')
  }),
  actions: {
    login(userData) {
      // 데이터가 넘어오지 않았을 경우를 대비한 방어 로직
      this.userName = userData.name || '';
      this.userEmail = userData.email || '';
      this.userPicture = userData.picture || '';
      this.isLoggedIn = true;

      localStorage.setItem('userName', this.userName);
      localStorage.setItem('userEmail', this.userEmail);
      localStorage.setItem('userPicture', this.userPicture);
    },
    logout() {
      this.userName = '';
      this.userEmail = '';
      this.userPicture = '';
      this.isLoggedIn = false;
      localStorage.clear();
    }
  }
})