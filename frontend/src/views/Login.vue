<template>
  <!-- 💡 수정 1: 전체 화면을 감싸는 컨테이너 추가 (100dvh 적용) -->
  <!-- 모바일에서 주소창이 오르락내리락 해도 화면이 잘리지 않게 중앙 정렬해 줍니다. -->
  <div class="min-h-[100dvh] flex items-center justify-center p-4">
    
    <!-- 💡 수정 2: 메인 박스 여백 및 둥글기 조절 -->
    <!-- 모바일: p-6 (여백 축소), rounded-2xl (약간 덜 둥글게) -->
    <!-- PC(md 이상): p-8 (원래대로 넓게), rounded-3xl (원래대로 둥글게) -->
    <div
      class="w-full max-w-md mx-auto bg-white dark:bg-zinc-800 p-6 md:p-8 rounded-2xl md:rounded-3xl shadow-[0_8px_30px_rgb(0,0,0,0.04)] dark:shadow-[0_8px_30px_rgb(0,0,0,0.2)] border border-zinc-100 dark:border-zinc-700 animate-fade-in-up transition-all duration-300">

      <div class="text-center mb-6 md:mb-8">
        <div
          class="size-10 md:size-12 bg-blue-600 rounded-xl flex items-center justify-center mx-auto mb-3 md:mb-4 shadow-lg shadow-blue-200 dark:shadow-blue-900/20">
          <img src="@/assets/logo-checkine.png" alt="Checkine Logo"
            class="size-full object-cover scale-125 transition-transform duration-300" />
        </div>
        <!-- 💡 수정 3: 폰트 크기 반응형 -->
        <h2 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">Checkine 시작하기</h2>
        <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">AI 기반 스마트 근태관리 엔진</p>
      </div>

      <div v-if="sysMessage"
        class="mb-6 p-3 rounded-xl flex items-center gap-2 text-sm font-bold animate-fade-in-up transition-colors"
        :class="isError ? 'bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 border border-red-100 dark:border-red-800/50' : 'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 border border-emerald-100 dark:border-emerald-800/50'">
        <AlertCircle v-if="isError" class="size-4 shrink-0" />
        <CheckCircle2 v-else class="size-4 shrink-0" />
        <p class="text-xs md:text-sm">{{ sysMessage }}</p>
      </div>

      <div class="flex p-1 bg-zinc-100 dark:bg-zinc-900/50 rounded-xl mb-6 transition-colors">
        <button @click="switchMode('login')" class="flex-1 py-2 text-sm font-bold rounded-lg transition-all"
          :class="mode === 'login' ? 'bg-white dark:bg-zinc-700 text-zinc-900 dark:text-white shadow-sm' : 'text-zinc-500 dark:text-zinc-400 hover:text-zinc-700 dark:hover:text-zinc-300'">
          로그인
        </button>
        <button @click="switchMode('signup')" class="flex-1 py-2 text-sm font-bold rounded-lg transition-all"
          :class="mode === 'signup' ? 'bg-white dark:bg-zinc-700 text-zinc-900 dark:text-white shadow-sm' : 'text-zinc-500 dark:text-zinc-400 hover:text-zinc-700 dark:hover:text-zinc-300'">
          회원가입
        </button>
      </div>

      <form @submit.prevent="handleSubmit" class="space-y-4">
        <!-- 입력 폼 부분은 이미 모바일에 최적화되어 있어 그대로 유지합니다! -->
        <div v-if="mode === 'signup'" class="space-y-1.5 animate-fade-in-up">
          <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1 transition-colors">Name</label>
          <div class="relative">
            <User class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500 transition-colors" />
            <input v-model="formData.name" type="text" placeholder="홍길동" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-sm md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1 transition-colors">Email</label>
          <div class="relative">
            <Mail class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500 transition-colors" />
            <input v-model="formData.email" type="email" placeholder="user@example.com" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-sm md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>

        <div class="space-y-1.5">
          <div class="flex justify-between items-center px-1">
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase transition-colors">Password</label>
            <a v-if="mode === 'login'" href="#"
              class="text-[11px] font-bold text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-colors">비밀번호 찾기</a>
          </div>
          <div class="relative">
            <Lock class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500 transition-colors" />
            <input v-model="formData.password" type="password" placeholder="••••••••" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-sm md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>

        <button type="submit" :disabled="isLoading"
          class="w-full py-3 mt-2 bg-zinc-900 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl font-bold flex items-center justify-center gap-2 transition-all disabled:opacity-70 shadow-md">
          <Loader2 v-if="isLoading" class="size-4 animate-spin" />
          <span v-else>{{ mode === 'login' ? '로그인' : '계정 생성하기' }}</span>
          <ArrowRight v-if="!isLoading" class="size-4" />
        </button>
      </form>

      <div class="flex items-center gap-3 my-5 md:my-6">
        <div class="flex-1 h-px bg-zinc-100 dark:bg-zinc-700 transition-colors"></div>
        <span class="text-[10px] md:text-xs font-bold text-zinc-400 dark:text-zinc-500 uppercase transition-colors">Or continue with</span>
        <div class="flex-1 h-px bg-zinc-100 dark:bg-zinc-700 transition-colors"></div>
      </div>

      <button @click="handleGoogleLogin" type="button"
        class="w-full py-3 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 hover:bg-zinc-50 dark:hover:bg-zinc-700 rounded-xl font-bold flex items-center justify-center gap-3 transition-all shadow-sm text-sm md:text-base">
        <!-- SVG 코드는 동일 유지 -->
        <svg class="size-5" viewBox="0 0 24 24">
          <path d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z" fill="#4285F4" />
          <path d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z" fill="#34A853" />
          <path d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z" fill="#FBBC05" />
          <path d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z" fill="#EA4335" />
        </svg>
        <span class="text-zinc-700 dark:text-zinc-300 transition-colors">Google로 시작하기</span>
      </button>
    </div>
  </div>

  <Teleport to="body">
    <div v-if="showWelcomeModal"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm animate-fade-in-up transition-colors duration-300">
      
      <!-- 💡 수정 4: 모달 창 역시 모바일에서 여백을 살짝 줄이고, 화면에 꽉 차지 않게 안전 여백(p-4)을 줍니다 -->
      <div
        class="bg-white dark:bg-zinc-800 p-6 md:p-8 rounded-2xl md:rounded-3xl shadow-2xl max-w-sm w-full text-center transform transition-all scale-100 border border-transparent dark:border-zinc-700">

        <div
          class="size-14 md:size-16 bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 rounded-full flex items-center justify-center mx-auto mb-4 md:mb-5 shadow-inner transition-colors">
          <PartyPopper class="size-7 md:size-8" />
        </div>

        <h3 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 mb-2 transition-colors">환영합니다!</h3>
        <p class="text-sm md:text-[0.95rem] text-zinc-500 dark:text-zinc-400 mb-6 md:mb-8 leading-relaxed transition-colors">
          <strong class="text-blue-600 dark:text-blue-400">{{ formData.name }}</strong>님,<br>
          {{ mode === 'signup' ? 'Checkine의 멤버가 되신 것을 축하합니다.' : 'Checkine 서비스를 시작할게요!' }}
        </p>

        <button @click="closeModalAndLogin"
          class="w-full py-3 md:py-3.5 bg-zinc-900 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl font-bold transition-all shadow-md text-sm md:text-base">
          {{ mode === 'signup' ? '로그인하러 가기' : '서비스 시작하기' }}
        </button>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, reactive } from 'vue';
import { useAuthStore } from '@/stores/auth';
import { signInWithPopup, GoogleAuthProvider } from "firebase/auth";
import { setPersistence, browserSessionPersistence } from "firebase/auth";
import { auth } from '../firebase';
import { Mail, Lock, User, ArrowRight, Loader2, AlertCircle, CheckCircle2, PartyPopper } from 'lucide-vue-next';

const API_BASE_URL = 'https://best-semi-destinations-crossing.trycloudflare.com';
const authStore = useAuthStore();

const mode = ref('login'); // 'login' | 'signup'
const isLoading = ref(false);
const isError = ref(false);
const sysMessage = ref('');
const showWelcomeModal = ref(false);
const errorMessage = ref('');

const formData = reactive({
  name: '',
  email: '',
  password: ''
});

const switchMode = (newMode) => {
  mode.value = newMode;
  sysMessage.value = '';
  formData.name = '';
  formData.password = '';
  // 이메일은 편의상 남겨둡니다.
};

const showMessage = (msg, error = false) => {
  sysMessage.value = msg;
  isError.value = error;
  setTimeout(() => { sysMessage.value = ''; }, 5000);
};

// 모달 팝업 닫기 후 로그인 창으로 이동하기
const closeModalAndLogin = () => {
  showWelcomeModal.value = false;

  if (mode.value === 'signup') {
    switchMode('login');
  } else if (formData.tempUserData) {
    // 💡 tempUserData 안에 있는 값들을 스토어에 그대로 주입
    authStore.login(formData.tempUserData);

    formData.tempUserData = null; // 사용 후 비우기
  }
};

// 폼 제출 핸들러 (로컬 로그인 / 회원가입 분기)
const handleSubmit = async () => {
  isLoading.value = true;
  sysMessage.value = '';

  try {
    const endpoint = mode.value === 'login' ? '/api/auth/login/local' : '/api/auth/signup';
    const res = await fetch(`${API_BASE_URL}${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Bypass-Tunnel-Reminder': 'true'},
      body: JSON.stringify(formData)
    });

    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || '요청 처리 중 오류가 발생했습니다.');

    if (mode.value === 'signup') {
      showWelcomeModal.value = true;
    } else {

      let finalPicture = data.picture || null;
      if (finalPicture && finalPicture.includes('localhost:8000')) {
        const cleanUrl = finalPicture.split('?')[0];
        finalPicture = `${cleanUrl}?t=${new Date().getTime()}`;
      }
      formData.tempUserData = {
        userId: data.user_id,      // data.user_id -> userId
        userName: data.user_name,  // data.user_name -> userName
        role: data.role || "USER",
        picture: finalPicture,
        email: data.email,
        provider: 'LOCAL'
      };

      // 모달에 이름 표시를 위해 설정
      formData.name = data.user_name;
      showWelcomeModal.value = true;
    }
  } catch (error) {
    showMessage(error.message, true);
  } finally {
    isLoading.value = false;
  }
};

// 구글 로그인 함수
const handleGoogleLogin = async () => {
  const provider = new GoogleAuthProvider();
  isLoading.value = true;

  try {
    // 1. 세션 유지 설정
    await setPersistence(auth, browserSessionPersistence);

    // 2. 구글 팝업 실행
    const result = await signInWithPopup(auth, provider);
    const user = result.user;
    const idToken = await user.getIdToken(true);

    // 3. 우리 백엔드 서버에 검증 요청
    const response = await fetch(`${API_BASE_URL}/api/auth/google`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Bypass-Tunnel-Reminder': 'true'},
      body: JSON.stringify({ token: idToken })
    });

    const data = await response.json();

    if (response.ok) {
      console.log("구글 로그인 성공 데이터:", data);

      let finalPicture = data.picture || user.photoURL || null;
      if (finalPicture && finalPicture.includes('localhost:8000')) {
        const cleanUrl = finalPicture.split('?')[0];
        finalPicture = `${cleanUrl}?t=${new Date().getTime()}`;
      }

      // 💡 [중요] 즉시 로그인(authStore.login)하지 않고 데이터를 임시 보관!
      // 그래야 Home.vue의 watch가 작동하지 않아 페이지가 이동되지 않습니다.
      formData.tempUserData = {
        userId: data.user_id,
        userName: data.user_name,
        role: data.role || "USER",
        picture: finalPicture,
        email: data.email || user.email,
        provider: 'GOOGLE'
      };

      // 💡 모달에 표시될 이름 설정 및 모달 오픈
      formData.name = data.user_name;

      // 약간의 지연 시간을 주어 브라우저 포커스가 완전히 돌아온 후 모달을 띄웁니다.
      setTimeout(() => {
        showWelcomeModal.value = true;
        isLoading.value = false;
      }, 100);

      // 세션 토큰은 미리 저장
      sessionStorage.setItem('token', idToken);
    } else {
      throw new Error(data.detail || "구글 인증 실패");
    }
  } catch (error) {
    console.error("구글 로그인 에러:", error);
    showMessage("구글 로그인 중 오류가 발생했습니다.", true);
    isLoading.value = false;
  }
};

</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.4s ease-out forwards;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(10px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>