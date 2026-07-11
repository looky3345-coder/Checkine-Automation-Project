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
        <p class="text-xs md:text-sm flex-1">{{ sysMessage }}</p>
        <button type="button" @click="sysMessage = ''" class="shrink-0 opacity-50 hover:opacity-100 transition-opacity">
          <X class="size-3.5" />
        </button>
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
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1 transition-colors">Email</label>
          <div class="relative">
            <Mail class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500 transition-colors" />
            <input v-model="formData.email" type="email" placeholder="user@example.com" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>

        <div class="space-y-1.5">
          <div class="flex justify-between items-center px-1">
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase transition-colors">Password</label>
            <button v-if="mode === 'login'" type="button" @click="showForgotModal = true"
              class="text-[11px] font-bold text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 transition-colors">비밀번호 찾기</button>
          </div>
          <div class="relative">
            <Lock class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500 transition-colors" />
            <input v-model="formData.password" type="password" placeholder="••••••••" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>
        <div v-if="mode === 'signup'" class="space-y-1.5 animate-fade-in-up">
  <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1 transition-colors">Invite Code</label>
  <div class="relative">
    <Hash class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500 transition-colors" />
    <input v-model="formData.inviteCode" type="text" placeholder="사업장 초대 코드를 입력하세요" required
      class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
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

  <!-- 비밀번호 찾기 모달 -->
  <Teleport to="body">
    <div v-if="showForgotModal"
      class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm animate-fade-in-up">
      <div class="bg-white dark:bg-zinc-800 p-6 md:p-8 rounded-2xl md:rounded-3xl shadow-2xl max-w-sm w-full border border-transparent dark:border-zinc-700">
        <h3 class="text-lg font-bold text-zinc-800 dark:text-zinc-100 mb-1">비밀번호 찾기</h3>
        <p class="text-sm text-zinc-500 dark:text-zinc-400 mb-5">가입한 이메일을 입력하면 재설정 링크를 보내드립니다.</p>

        <div v-if="forgotSuccess" class="text-center space-y-4">
          <div class="bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 border border-emerald-100 dark:border-emerald-800/50 rounded-xl p-4 text-sm font-bold">
            이메일을 확인해주세요. 재설정 링크가 발송됩니다.
          </div>
          <button @click="showForgotModal = false; forgotSuccess = false; forgotEmail = ''"
            class="w-full py-3 bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 rounded-xl font-bold transition-all">
            닫기
          </button>
        </div>

        <form v-else @submit.prevent="handleForgotPassword" class="space-y-4">
          <div class="relative">
            <Mail class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500" />
            <input v-model="forgotEmail" type="email" placeholder="user@example.com" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
          <div v-if="forgotError" class="p-3 rounded-xl bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 border border-red-100 dark:border-red-800/50 text-sm font-bold">
            {{ forgotError }}
          </div>
          <div class="flex gap-2">
            <button type="button" @click="showForgotModal = false; forgotEmail = ''; forgotError = ''"
              class="flex-1 py-3 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 rounded-xl font-bold transition-all">
              취소
            </button>
            <button type="submit" :disabled="forgotLoading"
              class="flex-[2] py-3 bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 rounded-xl font-bold flex items-center justify-center gap-2 transition-all disabled:opacity-70">
              <Loader2 v-if="forgotLoading" class="size-4 animate-spin" />
              <span v-else>링크 발송</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>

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
import { signInWithPopup, GoogleAuthProvider, setPersistence, browserLocalPersistence } from "firebase/auth";
import { auth } from '../firebase';
import { Mail, Lock, User, ArrowRight, Loader2, AlertCircle, CheckCircle2, PartyPopper, Hash, X } from 'lucide-vue-next';
import http from '@/api/axios';

const authStore = useAuthStore();

// 상대경로(/static/...)를 절대경로로 변환하는 헬퍼 (업로드된 프로필 사진 처리)
const resolveProfilePicture = (picture) => {
  if (!picture) return null;
  if (!picture.startsWith('http')) {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || '';
    const cleanPath = picture.split('?')[0];
    return `${baseUrl}${cleanPath}?t=${new Date().getTime()}`;
  }
  return picture; // 이미 절대 URL (Google 사진 등)
};

const mode = ref('login');
const isLoading = ref(false);
const isError = ref(false);
const sysMessage = ref('');
const showWelcomeModal = ref(false);

const showForgotModal = ref(false);
const forgotEmail = ref('');
const forgotLoading = ref(false);
const forgotError = ref('');
const forgotSuccess = ref(false);

const handleForgotPassword = async () => {
  forgotLoading.value = true;
  forgotError.value = '';
  try {
    await http.post('/api/auth/forgot-password', { email: forgotEmail.value });
    forgotSuccess.value = true;
  } catch (error) {
    forgotError.value = error.response?.data?.detail || '오류가 발생했습니다.';
  } finally {
    forgotLoading.value = false;
  }
};

const formData = reactive({
  name: '',
  email: '',
  password: '',
  inviteCode : '',
  tempUserData: null
});

const switchMode = (newMode) => {
  mode.value = newMode;
  sysMessage.value = '';
  formData.name = '';
  formData.password = '';
  formData.inviteCode = '';
};

const showMessage = (msg, error = false) => {
  sysMessage.value = msg;
  isError.value = error;
  setTimeout(() => { sysMessage.value = ''; }, 5000);
};

const closeModalAndLogin = () => {
  showWelcomeModal.value = false;
  
  if (formData.tempUserData) {
    // 💡 이제 authStore.login 액션이 실행되면서 localStorage와 Pinia가 동시에 꽉 채워집니다.
    authStore.login(formData.tempUserData);
    formData.tempUserData = null;
  } else {
    switchMode('login');
  }
};
// 1. 로컬 로그인 / 회원가입 핸들러
const handleSubmit = async () => {
  isLoading.value = true;
  sysMessage.value = '';

  try {
    // ==========================================
    // 1. 로그인 모드일 때 처리
    // ==========================================
    if (mode.value === 'login') {
      const endpoint = '/api/auth/login/local';
      const payload = { email: formData.email, password: formData.password };
      
      const res = await http.post(endpoint, payload);
      const data = res.data; 

      const finalPicture = resolveProfilePicture(data.picture);

      // 💡 Pinia 규격(userId, userName)에 완벽하게 일치시킴
      formData.tempUserData = {
        userId: data.user_id,
        userName: data.user_name,
        role: data.role || "USER",
        picture: finalPicture,
        email: data.email,
        provider: 'LOCAL',
        token: data.token || null,
        refresh_token: data.refresh_token || null,
        department: data.department || null,
        position: data.position || null,
      };

      formData.name = data.user_name;
      showWelcomeModal.value = true;
      return; 
    }

    // ==========================================
    // 2. 회원가입(signup) 모드일 때 로직 분리
    // ==========================================
    if (formData.tempUserData && formData.tempUserData.provider === 'GOOGLE') {
      const endpoint = '/api/auth/signup/google';
      const payload = {
        uid: formData.tempUserData.uid,
        email: formData.tempUserData.email,
        name: formData.name, 
        picture: formData.tempUserData.picture,
        inviteCode: formData.inviteCode 
      };

      const res = await http.post(endpoint, payload);
      const data = res.data; // 💡 백엔드가 리턴해 준 가입 완료된 유저 정보

      // 💡 핵심: Pinia 스토어 액션(login)이 기대하는 정확한 키 규칙으로 변환하여 대기
      formData.tempUserData = {
        userId: data.user_id,
        userName: data.user_name,
        role: data.role || "USER",
        picture: data.picture || formData.tempUserData.picture,
        email: data.email || formData.tempUserData.email,
        provider: 'GOOGLE',
        department: data.department || null,
        position: data.position || null,
      };

      if (formData.tempUserData.userId) {
        sessionStorage.setItem('token', formData.tempUserData.userId); 
      }
      
      formData.name = data.user_name;
      showWelcomeModal.value = true;
    } 
    else {
      const endpoint = '/api/auth/signup/invite';
      const payload = { 
        email: formData.email, 
        password: formData.password, 
        name: formData.name, 
        inviteCode: formData.inviteCode 
      };

      const res = await http.post(endpoint, payload);
      const data = res.data;
      formData.tempUserData = {
        userId: data.user_id,
        userName: data.user_name,
        role: data.role || 'USER',
        picture: resolveProfilePicture(data.picture),
        email: data.email,
        provider: 'LOCAL',
        token: data.token || null,
        refresh_token: data.refresh_token || null,
        department: data.department || null,
        position: data.position || null,
      };
      formData.name = data.user_name;
      showWelcomeModal.value = true;
    }

  } catch (error) {
    const serverDetail = error.response?.data?.detail;
    const errorMsg = typeof serverDetail === 'string' 
      ? serverDetail 
      : serverDetail?.message || '요청 처리 중 오류가 발생했습니다.';
      
    showMessage(errorMsg, true);
  } finally {
    isLoading.value = false;
  }
};

// 2. 구글 로그인 함수
const handleGoogleLogin = async () => {
  const provider = new GoogleAuthProvider();
  isLoading.value = true;

  try {
    await setPersistence(auth, browserLocalPersistence);
    const result = await signInWithPopup(auth, provider);
    const user = result.user;
    const idToken = await user.getIdToken(true);

    const res = await http.post('/api/auth/google', { token: idToken });
    const data = res.data;

    const finalPicture = resolveProfilePicture(data.picture);

    formData.tempUserData = {
      userId: data.user_id,
      userName: data.user_name,
      role: data.role || 'USER',
      picture: finalPicture,
      email: data.email,
      provider: 'GOOGLE',
      token: data.token || null,
      refresh_token: data.refresh_token || null,
      department: data.department || null,
      position: data.position || null,
    };
    formData.name = data.user_name;

    showWelcomeModal.value = true;
    sessionStorage.setItem('token', idToken);
    
  } catch (error) {
    console.error("구글 로그인 에러:", error);
    
    // 💡 핵심: 백엔드에서 보낸 에러 정보 확인
    const errorDetail = error.response?.data?.detail;

    if (error.response?.status === 400 && errorDetail?.needs_onboarding) {
      // 1. 신규 유저 정보 저장 (백엔드에서 받은 데이터 활용)
      formData.tempUserData = {
        uid: errorDetail.uid,
        email: errorDetail.email,
        name: errorDetail.name,
        picture: errorDetail.picture,
        provider: 'GOOGLE'
      };

      // 2. 가입 모드로 전환 (이걸 하면 초대코드 입력창이 뜨도록 UI 구성되어 있어야 합니다)
      mode.value = 'signup'; 
      formData.name = errorDetail.name;
      formData.email = errorDetail.email;

      showMessage("거의 다 되었습니다! 초대 코드를 입력하여 가입을 완료해주세요.");
    } else {
      // 일반적인 로그인 실패
      const errorMsg = errorDetail?.message || "구글 로그인 중 오류가 발생했습니다.";
      showMessage(errorMsg, true);
    }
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
