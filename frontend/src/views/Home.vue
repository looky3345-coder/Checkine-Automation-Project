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
           <h1 class="text-3xl font-bold text-zinc-800 dark:text-zinc-100">Smart AI Engine, Checkine</h1>
           <p class="mt-2 text-zinc-500 dark:text-zinc-400">프로젝트 소개글...</p>
        </div>

        <div v-else-if="activeItem === 'Login'" class="flex items-center justify-center min-h-[70vh]">
          <LoginView />
        </div>

        <div v-else class="max-w-7xl mx-auto h-full">
           <CheckView v-if="activeItem === '근태 시스템' && authStore.isLoggedIn" />
           <CalendarView v-else-if="activeItem === '캘린더'" />
           <AnalyticsView v-else-if="activeItem === '근태 통계' && authStore.isLoggedIn" />
           <UsersView v-else-if="activeItem === '회원 관리자' && authStore.isAdmin" />
           <ProfileView v-else-if="activeItem === '프로필' && authStore.isLoggedIn" />
           <SettingsView v-else-if="activeItem === '설정' && authStore.isLoggedIn" />
           
           <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 dark:text-zinc-400 gap-5 min-h-[60vh] animate-fade-in-up">
              </div>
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