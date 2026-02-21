<template>
  <div class="login-wrapper">
    <div class="login-container">
      <h2>로그인</h2>
      
      <form @submit.prevent="handleLogin">
        <div class="input-group">
          <label for="username">아이디</label>
          <!-- 🚨 끝에 슬래시(/)를 넣어서 태그를 닫아주었습니다! -->
          <input type="text" id="username" v-model="username" placeholder="아이디를 입력하세요" required />
        </div>
        
        <div class="input-group">
          <label for="password">비밀번호</label>
          <!-- 🚨 끝에 슬래시(/)를 넣어서 태그를 닫아주었습니다! -->
          <input type="password" id="password" v-model="password" placeholder="비밀번호를 입력하세요" required />
        </div>
        
        <button type="submit" class="login-btn">로그인</button>
      </form>

      <!-- 에러 메시지 표시 영역 -->
      <transition name="fade">
             <p v-if="errorMessage" class="error-msg">{{ errorMessage }}</p>
      </transition>

      <!-- 구글 로그인 추가 영역 -->
      <div class="divider">또는</div>
      
      <button type="button" @click="handleGoogleLogin" class="google-btn">
        <!-- 구글 로고 -->
        <svg class="google-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="20px" height="20px">
          <path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/>
          <path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/>
          <path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/>
          <path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/>
        </svg>
        구글 계정으로 로그인
      </button>
    </div>
  </div>
</template>
<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';

// 🔥 Firebase 기능 불러오기
import { signInWithPopup, GoogleAuthProvider } from "firebase/auth";
import { setPersistence, browserSessionPersistence } from "firebase/auth";
import { auth } from '../firebase'; // 본인의 firebase.js 경로 확인!

const router = useRouter();

// 상태 저장 변수
const username = ref('');
const password = ref('');
const errorMessage = ref('');

// ✅ 1. 기존 일반 (아이디/비밀번호) 로그인 함수
const handleLogin = async () => {
  errorMessage.value = '';
  try {
    const response = await fetch('http://localhost:8000/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        username: username.value,
        password: password.value,
      }),
    });

    const data = await response.json();

    if (response.ok) {
      alert(data.message);
      // 토큰 저장 후 메인 페이지로 이동
      sessionStorage.setItem('token', data.token);
      router.push('/'); 
    } else {
      errorMessage.value = data.detail;
    }
  } catch (error) {
    errorMessage.value = "서버와 통신할 수 없습니다.";
  }
};

// ✅ 2. 새로 추가된 구글 로그인 함수
const handleGoogleLogin = async () => {
  errorMessage.value = ''; 
  const provider = new GoogleAuthProvider();
  
  try {
    // 🔥 핵심 1: 팝업을 띄우기 "직전"에 무조건 세션(일회용) 모드로 강제 설정!
    await setPersistence(auth, browserSessionPersistence);

    // 1) 구글 로그인 팝업 띄우기
    const result = await signInWithPopup(auth, provider);
    
    // 2) 구글이 발급한 ID Token 꺼내기
    const idToken = await result.user.getIdToken();
    
    // 3) 백엔드(FastAPI)로 토큰 전송하여 검증
    const response = await fetch('http://localhost:8000/api/auth/google', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ token: idToken })
    });

    const data = await response.json();

    if (response.ok) {
      alert(`${data.user_name}님, 구글 로그인 성공!`);
      
      // 🔥 핵심 2: 구글 로그인 성공 시에도 꼭 'sessionStorage'에 열쇠를 넣어줘야 라우터가 통과시켜 줍니다!
      // (기존에 주석 처리되어 있었다면 꼭 풀어주세요)
      sessionStorage.setItem('token', idToken); // 백엔드가 넘겨주는 자체 토큰이 있다면 data.token으로 쓰세요.
      
      router.push('/'); // 메인 페이지로 이동
    } else {
      errorMessage.value = "구글 인증 실패: " + data.detail;
    }
  } catch (error) {
    console.error("구글 로그인 에러:", error);
    errorMessage.value = "구글 로그인 중 오류가 발생했습니다.";
  }
};
</script>

<style scoped>
/* 화면 전체 배경 */
.login-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f4f7f6;
  font-family: 'Pretendard', sans-serif;
}

/* 로그인 박스 */
.login-container {
  background-color: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  width: 100%;
  max-width: 400px;
}

h2 {
  text-align: center;
  margin-bottom: 30px;
  color: #333;
}

/* 입력 필드 */
.input-group {
  margin-bottom: 20px;
}
.input-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #666;
  font-weight: bold;
}
.input-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  transition: border-color 0.3s;
}
.input-group input:focus {
  border-color: #007BFF;
  outline: none;
}

/* 일반 로그인 버튼 */
.login-btn {
  width: 100%;
  padding: 14px;
  background-color: #007BFF;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
}
.login-btn:hover {
  background-color: #0056b3;
}

/* 에러 메시지 */
.error-msg {
  color: #ff4d4f;
  text-align: center;
  font-size: 14px;
  margin-top: 15px;
}

/* -------------------------------------
   ✅ 새로 추가된 구글 로그인용 CSS 
-------------------------------------- */
.divider {
  text-align: center;
  margin: 24px 0;
  color: #999;
  font-size: 13px;
  position: relative;
}
/* 구분선 디자인 (선 - 또는 - 선) */
.divider::before,
.divider::after {
  content: "";
  position: absolute;
  top: 50%;
  width: 40%;
  height: 1px;
  background-color: #eee;
}
.divider::before { left: 0; }
.divider::after { right: 0; }

.google-btn {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 10px; /* 로고와 글자 사이 간격 */
  width: 100%;
  padding: 12px;
  background-color: #fff;
  color: #333;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 15px;
  font-weight: bold;
  cursor: pointer;
  transition: background-color 0.3s;
}
.google-btn:hover {
  background-color: #f8f9fa;
}
.google-icon {
  width: 20px;
  height: 20px;
}
/* 뷰(Vue)가 자동으로 만들어주는 애니메이션 클래스들 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.5s ease, transform 0.5s ease;
}

/* 처음 나타나기 직전 & 완전히 사라졌을 때의 상태 */
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-10px); /* 위에서 아래로 살짝 내려오는 효과 */
}
</style>