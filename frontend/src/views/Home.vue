<template>
  <!-- 💡 수정 1: h-screen을 h-[100dvh]로 변경하여 모바일 주소창 잘림 방지 -->
  <div
    class="flex w-full h-[100dvh] overflow-hidden bg-white dark:bg-zinc-950 text-zinc-900 dark:text-zinc-100 font-sans antialiased transition-colors duration-300">

    <Sidebar class="shrink-0" :isOpen="isSidebarOpen" :activeItem="activeItem" :navItems="navigationItems"
  :accountItems="settingsItems" @update:activeItem="activeItem = $event" 
  @close="isSidebarOpen = false" />

    <div class="flex flex-1 flex-col min-w-0 bg-white dark:bg-zinc-900 relative transition-colors duration-300">

      <Header :activeTitle="activeItem" :isLoggedIn="authStore.isLoggedIn" @toggle="isSidebarOpen = !isSidebarOpen"
        @go-to-login="activeItem = 'Login'" />

      <!-- 💡 수정 2: 모바일에서는 패딩을 p-4로 줄여서 화면을 더 넓게 씀 (PC는 p-6) -->
      <main class="flex-1 overflow-y-auto p-4 md:p-6 scroll-smooth">

        <div v-if="activeItem === '메인 페이지'"
          class="relative flex flex-col items-center justify-center min-h-[75vh] p-2 md:p-4 text-center overflow-hidden w-full">

          <!-- 💡 수정 3: 배경 블러 효과 모바일 크기 대응 (모바일은 300px, PC는 500px) -->
          <div
            class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[300px] h-[300px] md:w-[500px] md:h-[500px] bg-gradient-to-tr from-indigo-100/40 via-purple-50/30 to-blue-50/40 rounded-full blur-[80px] md:blur-[100px] pointer-events-none">
          </div>

          <div class="z-10 space-y-6 md:space-y-8 animate-fade-in-up">

            <div
              class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/80 backdrop-blur-md border border-indigo-100 text-indigo-600 text-[11px] md:text-[12px] font-bold shadow-sm mb-2 md:mb-4">
              <div class="size-2 bg-indigo-500 rounded-full animate-pulse"></div>
              Smart Attendance Service
            </div>

            <!-- 💡 수정 4: 메인 타이틀 크기 반응형 (모바일 3xl, PC 6xl) -->
            <h1 class="text-3xl md:text-6xl font-black text-zinc-900 tracking-tight leading-tight">
              Project <br />
              <span class="text-transparent bg-clip-text bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-500">
                Checkine Dashboard
              </span>
            </h1>

            <div class="min-h-[1.5rem] mt-3 md:mt-4">
              <!-- 💡 타이핑 텍스트 모바일 크기 대응 -->
              <p class="text-base md:text-lg text-zinc-500 dark:text-zinc-400 font-medium break-keep">
                {{ typedText }}<span
                  class="inline-block w-[2px] h-4 md:h-5 ml-1 bg-indigo-400 animate-pulse align-middle"></span>
              </p>
            </div>

            <!-- 💡 수정 5: 기능 설명 칩 크기 조절 (모바일에서 두 줄로 예쁘게 떨어지도록) -->
            <div class="flex flex-wrap justify-center gap-2 md:gap-3 mt-8 md:mt-12 opacity-0 animate-fade-in-up"
              style="animation-delay: 0.8s; animation-fill-mode: forwards;">
              <div v-for="feature in ['Deep Work 분석', '슬랙 연동 리포트', '근태 관리']" :key="feature"
                class="px-3 py-2 md:px-5 md:py-3 bg-white/60 backdrop-blur-sm border border-zinc-100 rounded-xl md:rounded-2xl shadow-sm hover:shadow-md hover:-translate-y-1 transition-all duration-300 text-xs md:text-sm font-bold text-zinc-700">
                {{ feature }}
              </div>
            </div>

          </div>
        </div>
        
        <div v-else-if="activeItem === 'Login'" class="flex items-center justify-center min-h-[70vh]">
          <LoginView />
        </div>

        <!-- 💡 수정 6: "로그인이 필요합니다" 공통 블록 반응형 적용 (폰트, 여백, 버튼 크기 조절) -->
        <!-- 아래 근태 시스템, 근태 통계, 회원 관리자, 프로필, 설정 모두 동일하게 적용됨 -->
        <div v-else-if="activeItem === '근태 시스템'" class="h-full">
          <CheckView v-if="authStore.isLoggedIn" />
          <div v-else
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-zinc-50 p-4 md:p-5 rounded-full border border-zinc-100 shadow-sm">
              <Clock class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">AI 근태 관리 기능을 사용하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>
        </div>

        <CalendarView v-else-if="activeItem === '캘린더'" />

        <div v-else-if="activeItem === '휴가 관리'" class="h-full">
          <LeaveView v-if="authStore.isLoggedIn" />
          <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-zinc-50 p-4 md:p-5 rounded-full border border-zinc-100 shadow-sm">
              <Palmtree class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">휴가 관리 기능을 사용하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'" class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>
        </div>

        <div v-else-if="activeItem === '근태 통계'" class="h-full">
          <AnalyticsView v-if="authStore.isLoggedIn" />
          <div v-else
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-zinc-50 p-4 md:p-5 rounded-full border border-zinc-100 shadow-sm">
              <BarChart3 class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">통계 대시보드를 보시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>
        </div>

        <div v-else-if="activeItem === '회원 관리자'" class="h-full">
          <div v-if="!authStore.isLoggedIn"
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-zinc-50 p-4 md:p-5 rounded-full border border-zinc-100 shadow-sm">
              <Users class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">팀원 관리 메뉴를 보시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>

          <div v-else-if="!authStore.isAdmin"
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-red-50 p-4 md:p-5 rounded-full border border-red-100 shadow-sm">
              <ShieldAlert class="size-10 md:size-12 text-red-500" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">접근 권한이 없습니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">이 메뉴는 인사 담당자 및 시스템 관리자 전용입니다.</p>
            </div>
            <button @click="activeItem = 'Home'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-zinc-800 hover:bg-zinc-900 text-white rounded-xl font-bold transition-all shadow-sm text-sm md:text-base">
              홈으로 돌아가기
            </button>
          </div>

          <UsersView v-else />
        </div>

        <div v-else-if="activeItem === '프로필'" class="h-full">
          <ProfileView v-if="authStore.isLoggedIn" />

          <div v-else
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-zinc-50 p-4 md:p-5 rounded-full border border-zinc-100 shadow-sm">
              <UserIcon class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">프로필 및 계정 설정을 관리하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>
        </div>

        <div v-else-if="activeItem === '설정'" class="h-full">
          <SettingsView v-if="authStore.isLoggedIn" />

          <div v-else
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div
              class="bg-zinc-50 dark:bg-zinc-800 p-4 md:p-5 rounded-full border border-zinc-100 dark:border-zinc-700 shadow-sm">
              <Settings class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800 dark:text-white">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500 dark:text-zinc-400">설정을 변경하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>
        </div>

        <!-- 사업장 관리 (ADMIN 전용) -->
        <div v-else-if="activeItem === '사업장 관리'" class="h-full">
          <div v-if="!authStore.isLoggedIn"
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-zinc-50 p-4 md:p-5 rounded-full border border-zinc-100 shadow-sm">
              <Building2 class="size-10 md:size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">사업장 관리 메뉴를 사용하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm text-sm md:text-base">
              로그인하러 가기
            </button>
          </div>
          <div v-else-if="!authStore.isAdmin"
            class="flex flex-col items-center justify-center h-full text-zinc-500 gap-4 md:gap-5 min-h-[60vh] animate-fade-in-up p-4">
            <div class="bg-red-50 p-4 md:p-5 rounded-full border border-red-100 shadow-sm">
              <ShieldAlert class="size-10 md:size-12 text-red-500" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-lg md:text-xl font-bold text-zinc-800">접근 권한이 없습니다</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500">이 메뉴는 관리자 전용입니다.</p>
            </div>
            <button @click="activeItem = '근태 시스템'"
              class="mt-2 mx-auto px-6 py-2.5 md:px-8 md:py-3 bg-zinc-800 hover:bg-zinc-900 text-white rounded-xl font-bold transition-all shadow-sm text-sm md:text-base">
              홈으로 돌아가기
            </button>
          </div>
          <BranchView v-else />
        </div>

        <div v-else class="flex flex-col items-center justify-center h-full text-zinc-400">
          <p>이 메뉴는 아직 준비 중입니다.</p>
        </div>

      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from "vue";
import { useAuthStore } from '@/stores/auth';
import LoginView from './Login.vue';
import Sidebar from "./components/layout/Sidebar.vue";
import Header from "./components/layout/Header.vue";
import CheckView from "./Check.vue";
import CalendarView from "./Calendar.vue";
import AnalyticsView from "./Analytics.vue";
import ProfileView from "./Profile.vue";
import SettingsView from "./Settings.vue";
import UsersView from "./Users.vue";
import BranchView from "./Branch.vue";
import LeaveView from "./Leave.vue";
import { Home, BarChart3, Users, Clock, Calendar as CalendarIcon, Bell, Settings, User as UserIcon, ShieldAlert, Building2, Palmtree } from "lucide-vue-next";

const authStore = useAuthStore();
const isSidebarOpen = ref(window.innerWidth >= 768);

// 💡 수정 1: 로그인되어 있으면 첫 진입 화면을 '근태 시스템' 또는 '메인 페이지'로 깔끔하게 통일
const activeItem = ref(authStore.isLoggedIn ? "근태 시스템" : "메인 페이지");

const typedText = ref('');
const fullText = "AI와 함께하는 근태 관리 서비스, 당신과 함께합니다.";

// 💡 수정 2: 로그인 성공 시 화면을 'Check'가 아니라 navigationItems에 정의된 '근태 시스템'으로 정확히 변경!
watch(() => authStore.isLoggedIn, (newValue) => {
  if (newValue === true) {
    activeItem.value = '근태 시스템';
  }
});

const navigationItems = computed(() => {
  const items = [
    { title: "메인 페이지", icon: Home },
    { title: "근태 시스템", icon: Clock },
    { title: "캘린더", icon: CalendarIcon },
    { title: "근태 통계", icon: BarChart3 },
    { title: "휴가 관리", icon: Palmtree },
    { title: "회원 관리자", icon: Users },
  ];
  if (authStore.isAdmin) {
    items.push({ title: "사업장 관리", icon: Building2, adminOnly: true });
  }
  return items;
});

const settingsItems = [
  { title: "알림", icon: Bell },
  { title: "설정", icon: Settings },
  { title: "프로필", icon: UserIcon },
];

onMounted(() => {
  // 💡 수정 3: 새로고침 시 이름뿐만 아니라 '이메일' 및 주요 정보가 누락되지 않도록 로컬스토리지 백업 데이터 재매핑
  if (authStore.isLoggedIn) {
    const savedName = localStorage.getItem('user_name');
    const savedEmail = localStorage.getItem('user_email');
    const savedRole = localStorage.getItem('user_role');
    const savedPicture = localStorage.getItem('user_picture');

    if (savedName) authStore.userName = savedName;
    if (savedEmail) authStore.userEmail = savedEmail;
    if (savedRole) authStore.userRole = savedRole;
    if (savedPicture) authStore.userPicture = savedPicture;
    
    // 💡 초기 진입 메뉴를 '근태 시스템'으로 안전하게 고정
    activeItem.value = '근태 시스템';
  }

  let charIndex = 0;
  const typeEffect = () => {
    if (charIndex < fullText.length) {
      typedText.value += fullText.charAt(charIndex);
      charIndex++;
      setTimeout(typeEffect, 60);
    }
  };

  setTimeout(typeEffect, 600);
});
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.8s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(25px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.bg-clip-text {
  -webkit-background-clip: text;
}
</style>