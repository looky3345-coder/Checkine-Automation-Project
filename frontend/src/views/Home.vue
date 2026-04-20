<template>
  <div class="flex w-full h-screen overflow-hidden bg-white dark:bg-zinc-950 text-zinc-900 dark:text-zinc-100 font-sans antialiased transition-colors duration-300">
    
    <Sidebar 
      class="shrink-0"
      :isOpen="isSidebarOpen" 
      :activeItem="activeItem" 
      :navItems="navigationItems"
      :accountItems="settingsItems"
      @update:activeItem="activeItem = $event"
    />

    <div class="flex flex-1 flex-col min-w-0 bg-white dark:bg-zinc-900 relative transition-colors duration-300">
      
      <Header 
        :activeTitle="activeItem" 
        :isLoggedIn="authStore.isLoggedIn"
        @toggle="isSidebarOpen = !isSidebarOpen"
        @go-to-login="activeItem = 'Login'" 
      />

      <main class="flex-1 overflow-y-auto p-6 scroll-smooth">
        
        <div v-if="activeItem === '메인 페이지'" class="flex flex-col items-center justify-center min-h-[70vh] p-4 text-center">
           <h1 class="text-3xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">Smart AI Engine, Checkine</h1>
           <p class="mt-2 text-zinc-500 dark:text-zinc-400">프로젝트 소개글...</p>
        </div>
        <div v-else-if="activeItem === 'Login'" class="flex items-center justify-center min-h-[70vh]">
          <LoginView />
        </div>
        

        <div v-else-if="activeItem === '근태 시스템'" class="h-full">
          <CheckView v-if="authStore.isLoggedIn" />
          <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
            <div class="bg-zinc-50 p-5 rounded-full border border-zinc-100 shadow-sm">
              <Clock class="size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-[0.95rem] text-zinc-500">AI 근태 관리 기능을 사용하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'" class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center">
              로그인하러 가기
            </button>
          </div>
        </div>

        <CalendarView v-else-if="activeItem === '캘린더'" />

        <div v-else-if="activeItem === '근태 통계'" class="h-full">
          <AnalyticsView v-if="authStore.isLoggedIn" />
          <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
            <div class="bg-zinc-50 p-5 rounded-full border border-zinc-100 shadow-sm">
              <BarChart3 class="size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-[0.95rem] text-zinc-500">통계 대시보드를 보시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'" class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center">
              로그인하러 가기
            </button>
          </div>
        </div>

        <div v-else-if="activeItem === '회원 관리자'" class="h-full">
          
          <div v-if="!authStore.isLoggedIn" class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
            <div class="bg-zinc-50 p-5 rounded-full border border-zinc-100 shadow-sm">
              <Users class="size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-[0.95rem] text-zinc-500">팀원 관리 메뉴를 보시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'" class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm">
              로그인하러 가기
            </button>
          </div>

          <div v-else-if="!authStore.isAdmin" class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
            <div class="bg-red-50 p-5 rounded-full border border-red-100 shadow-sm">
              <ShieldAlert class="size-12 text-red-500" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-xl font-bold text-zinc-800">접근 권한이 없습니다</h3>
              <p class="text-[0.95rem] text-zinc-500">이 메뉴는 인사 담당자 및 시스템 관리자 전용입니다.</p>
            </div>
            <button @click="activeItem = 'Home'" class="mt-2 mx-auto px-8 py-3 bg-zinc-800 hover:bg-zinc-900 text-white rounded-xl font-bold transition-all shadow-sm">
              홈으로 돌아가기
            </button>
          </div>

          <UsersView v-else />
          
        </div>

        
        
        <div v-else-if="activeItem === '프로필'" class="h-full">
          <ProfileView v-if="authStore.isLoggedIn" />
          
          <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
            <div class="bg-zinc-50 p-5 rounded-full border border-zinc-100 shadow-sm">
              <UserIcon class="size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
              <p class="text-[0.95rem] text-zinc-500">프로필 및 계정 설정을 관리하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'" class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center">
              로그인하러 가기
            </button>
          </div>
        </div>

        <div v-else-if="activeItem === '설정'" class="h-full">
          <SettingsView v-if="authStore.isLoggedIn" />
          
          <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
            <div class="bg-zinc-50 dark:bg-zinc-800 p-5 rounded-full border border-zinc-100 dark:border-zinc-700 shadow-sm">
              <Settings class="size-12 text-zinc-400" />
            </div>
            <div class="text-center space-y-1">
              <h3 class="text-xl font-bold text-zinc-800 dark:text-white">로그인이 필요합니다</h3>
              <p class="text-[0.95rem] text-zinc-500 dark:text-zinc-400">설정을 변경하시려면 먼저 로그인해주세요.</p>
            </div>
            <button @click="activeItem = 'Login'" class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center">
              로그인하러 가기
            </button>
          </div>
        </div>
        
        <div v-else class="flex flex-col items-center justify-center h-full text-zinc-400">
          <p>이 메뉴는 아직 준비 중입니다.</p>
        </div>

      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, watch , onMounted} from "vue";
import { useAuthStore } from '@/stores/auth';
import LoginView from './Login.vue'; 
import Sidebar from "./components/layout/Sidebar.vue";
import Header from "./components/layout/Header.vue";
import CheckView from "./Check.vue";
import CalendarView from "./Calendar.vue";
import AnalyticsView from "./Analytics.vue";
import ProfileView from "./Profile.vue";
import SettingsView from "./Settings.vue";
import UsersView from "./Users.vue"; // 💡 Users 임포트 확인!
import { Home, Search, Users, FileText, BarChart3, Mail, Calendar as CalendarIcon, Bell, Settings, User as UserIcon, Clock, ShieldAlert} from "lucide-vue-next";

const authStore = useAuthStore();
const isSidebarOpen = ref(true);
const activeItem = ref(authStore.isLoggedIn ? "Check" : "Home");

watch(() => authStore.isLoggedIn, (newValue) => {
  if (newValue === true) {
    activeItem.value = 'Check';
  }
});

const navigationItems = [
  { title: "메인 페이지", icon: Home },
  { title: "근태 시스템", icon: Clock },
  { title: "캘린더", icon: CalendarIcon },
  { title: "근태 통계", icon: BarChart3 },
  { title: "회원 관리자", icon: Users },
  { title: "임시 문서", icon: FileText },
];

const settingsItems = [
  { title: "알림", icon: Bell },
  { title: "설정", icon: Settings },
  { title: "프로필", icon: UserIcon },
];

onMounted(() => {
  // 💡 새로고침 시 스토어에 이름이 '사용자'로 초기화되어 있다면 다시 읽어오기
  const savedName = localStorage.getItem('user_name');
  if (savedName && authStore.userName === '사용자') {
    authStore.userName = savedName;
  }
  
  // 로그인 상태라면 화면 이동
  if (authStore.isLoggedIn) {
    activeItem.value = 'Check';
  }
});
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.5s ease-out forwards;
}
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>