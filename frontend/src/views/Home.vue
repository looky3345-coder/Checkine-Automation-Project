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

        <CheckView v-else-if="activeItem === 'Check'" />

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