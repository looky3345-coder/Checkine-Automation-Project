<template>
  <div class="login-wrapper">
    <div class="login-container">
      <h2>로그인</h2>
      <!-- @submit.prevent로 폼 제출 시 새로고침 방지 -->
      <form @submit.prevent="handleLogin">
        
        <div class="input-group">
          <label for="username">아이디</label>
          <!-- v-model을 통해 입력값을 변수와 실시간으로 연결 -->
          <input type="text" id="username" v-model="username" placeholder="아이디를 입력하세요" required>
        </div>
        
        <div class="input-group">
          <label for="password">비밀번호</label>
          <input type="password" id="password" v-model="password" placeholder="비밀번호를 입력하세요" required>
        </div>
        
        <button type="submit" class="login-btn">로그인</button>
        
        <!-- 에러가 있을 때만 빨간색 메시지 표시 -->
        <p v-if="errorMessage" class="error-msg">{{ errorMessage }}</p>

      </form>
    </div>
  </div>
</template>

<script setup>
// 상단에 vue-router의 useRouter를 추가로 불러옵니다.
import { ref } from 'vue';
import { useRouter } from 'vue-router'; 

const router = useRouter(); // 라우터 기능 사용 준비
const username = ref('');
const password = ref('');
const errorMessage = ref('');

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
      
      // ✅ 1. 백엔드가 준 토큰을 브라우저에 저장 (이게 있어야 나중에 로그인 상태 유지 가능)
      localStorage.setItem('token', data.token);
      
      // ✅ 2. 메인 페이지로 화면 이동!
      router.push('/'); 
    } else {
      errorMessage.value = data.detail;
    }
  } catch (error) {
    errorMessage.value = "서버와 통신할 수 없습니다.";
  }
};
</script>

<style scoped>
/* 이전과 동일한 CSS에서 조금 수정됨 */
.login-wrapper {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  background-color: #f4f7f6;
  font-family: 'Pretendard', sans-serif;
}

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
}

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
  margin-bottom: 10px;
}

.login-btn:hover {
  background-color: #0056b3;
}

/* 에러 메시지 스타일 추가 */
.error-msg {
  color: #ff4d4f;
  text-align: center;
  font-size: 14px;
  margin-top: 10px;
}
</style>