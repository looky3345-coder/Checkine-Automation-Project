<template>
  <div class="w-full min-h-screen flex overflow-hidden bg-white font-sans antialiased">
    
    <Sidebar 
      :isOpen="isSidebarOpen" 
      :activeItem="activeItem" 
      :navItems="navigationItems"
      :accountItems="settingsItems"
      @update:activeItem="activeItem = $event"
    />

    <div class="flex flex-1 flex-col min-w-0 bg-white relative">
      
      <Header 
        :activeTitle="activeItem" 
        :isLoggedIn="authStore.isLoggedIn"
        @toggle="isSidebarOpen = !isSidebarOpen"
        @go-to-login="activeItem = 'Login'" 
      />

      <main class="flex-1 overflow-y-auto p-6 space-y-6">
        
        <div v-if="activeItem === 'Home'" class="flex flex-col items-center justify-center min-h-[75vh] p-4">
           <h1 class="text-3xl font-bold">Smart AI Engine, Checkine</h1>
           <p>프로젝트 소개글...</p>
        </div>

        <div v-else-if="activeItem === 'Login'" class="flex items-center justify-center min-h-[75vh]">
          <LoginView />
        </div>

        <div v-else-if="activeItem === 'Check'" class="h-full">
  
  <CheckView v-if="authStore.isLoggedIn" />
  
  <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
    <div class="bg-zinc-50 p-5 rounded-full border border-zinc-100 shadow-sm">
      <Clock class="size-12 text-zinc-400" />
    </div>
    <div class="text-center space-y-1">
      <h3 class="text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
      <p class="text-[0.95rem] text-zinc-500">AI 근태 관리 기능을 사용하시려면 먼저 로그인해주세요.</p>
    </div>
    <button 
  @click="activeItem = 'Login'" 
  class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center"
>
    
로그인하러 가기
    </button>
  </div>
  
</div>

<CalendarView v-else-if="activeItem === 'Calendar'" />

<div v-else-if="activeItem === 'Analytics'" class="h-full">
  <AnalyticsView v-if="authStore.isLoggedIn" />
  
  <div v-else class="flex flex-col items-center justify-center h-full text-zinc-500 gap-5 min-h-[60vh] animate-fade-in-up">
    <div class="bg-zinc-50 p-5 rounded-full border border-zinc-100 shadow-sm">
      <BarChart3 class="size-12 text-zinc-400" />
    </div>
    <div class="text-center space-y-1">
      <h3 class="text-xl font-bold text-zinc-800">로그인이 필요합니다</h3>
      <p class="text-[0.95rem] text-zinc-500">통계 대시보드를 보시려면 먼저 로그인해주세요.</p>
    </div>
    <button 
      @click="activeItem = 'Login'" 
      class="mt-2 mx-auto px-8 py-3 bg-blue-600 hover:bg-blue-700 text-white rounded-xl font-bold transition-all shadow-sm flex items-center justify-center"
    >
      로그인하러 가기
    </button>
  </div>
</div>
<div v-else-if="activeItem === 'Users'">
  <h2 class="text-2xl font-bold text-zinc-800">Users Management</h2>
</div>

        <div v-else-if="activeItem === 'Users'">
          <h2 class="text-2xl font-bold text-zinc-800">Users Management</h2>
        </div>
        
        <div v-else class="flex flex-col items-center justify-center h-full text-zinc-400">
          <p>이 메뉴는 아직 준비 중입니다.</p>
        </div>

      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from "vue";
import { useAuthStore } from '@/stores/auth'
import LoginView from './Login.vue' 
import Sidebar from "./components/layout/Sidebar.vue";
import Header from "./components/layout/Header.vue";
import CheckView from "./Check.vue";
import CalendarView from "./Calendar.vue";
import AnalyticsView from "./Analytics.vue";
import { Home, Search, Users, FileText, BarChart3, Mail, Calendar, Bell, Settings, User as UserIcon, Clock } from "lucide-vue-next";

const authStore = useAuthStore()
const isSidebarOpen = ref(true);
const activeItem = ref("Home"); // 기본 화면은 Home(소개글)

// 💡 자동 화면 전환 로직: 로그인이 완료되면 자동으로 'Check(출석)' 화면으로 보내줍니다!
watch(() => authStore.isLoggedIn, (newValue) => {
  if (newValue === true) {
    activeItem.value = 'Check';
  }
});

const navigationItems = [
  { title: "Home", icon: Home },
  { title: "Check", icon: Clock },
  { title: "Calendar", icon: Calendar },
  { title: "Users", icon: Users },
  { title: "Documents", icon: FileText },
  { title: "Analytics", icon: BarChart3 },
];

const settingsItems = [
  { title: "Notifications", icon: Bell },
  { title: "Settings", icon: Settings },
  { title: "Profile", icon: UserIcon },
];
</script>