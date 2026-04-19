import { defineStore } from 'pinia'
import { auth } from '@/firebase'; // 💡 파이어베이스 임포트 (경로는 프로젝트에 맞게 수정: 예 '../firebase')
import { signOut } from 'firebase/auth'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    // 💡 저장소에 값이 있으면 그 값을 쓰고, 없으면 기본값을 씁니다.
    isLoggedIn: localStorage.getItem('user_id') !== null,
    userId: localStorage.getItem('user_id') || null,
    userName: localStorage.getItem('user_name') || '사용자', // 💡 핵심
    userRole: localStorage.getItem('user_role') || 'USER',
    userPicture: localStorage.getItem('user_picture') || null, // 💡 이미지 실종 방지
    userEmail: localStorage.getItem('user_email') || '이메일 없음', 
    loginProvider: localStorage.getItem('login_provider') || 'LOCAL',
    userDept: localStorage.getItem('user_dept') || '미지정 부서',
    userPosition: localStorage.getItem('user_position') || '사원',
  }),
  getters: {
    // 💡 관리자인지 체크하는 간편한 도구
    isAdmin: (state) => state.userRole === 'ADMIN',
  },
  actions: {
    login(userData) {
      this.isLoggedIn = true;
      this.userId = userData.userId;
      this.userName = userData.userName;
      this.userRole = userData.role || 'USER';
      this.userPicture = userData.picture || null;
      this.userEmail = userData.email || '이메일 없음';
      this.loginProvider = userData.provider || 'LOCAL';
      this.userDept = userData.department || '미지정 부서';
      this.userPosition = userData.position || '사원';
      // 💡 브라우저 저장소에 꼼꼼히 기록 (Key 이름을 확실히 맞춤)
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

    logout() {
      this.isLoggedIn = false;
      this.userId = null;
      this.userName = '사용자';
      this.userPicture = null;
      this.userEmail = '이메일 없음';
      this.loginProvider = 'LOCAL';
      this.userDept = null;
      this.userPosition = '미지정 부서';
      localStorage.clear();
    }
  }
});