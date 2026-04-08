<template>
  <header class="flex h-[64px] items-center px-6 border-b border-zinc-200 bg-white">
    
    <div class="flex items-center gap-4">
      <button 
        @click="$emit('toggle')"
        class="p-1.5 hover:bg-zinc-100 rounded-md transition-colors text-zinc-500"
      >
        <PanelLeft class="size-[18px]" />
      </button>
      
      <div class="h-6 w-[1px] bg-zinc-200" />
      
      <h1 class="text-sm font-extrabold text-zinc-900 tracking-tight uppercase">
        {{ activeTitle === 'Home' ? 'Dashboard' : activeTitle }}
      </h1>
    </div>

    <div class="ml-auto flex items-center gap-3">
      
      <button 
        v-if="!authStore.isLoggedIn"
        @click="$emit('go-to-login')"
        class="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold rounded-lg transition-colors shadow-sm"
      >
        로그인
      </button>

      <div v-else class="flex items-center gap-3">
        
        <div class="flex items-center gap-2 px-3 py-1.5 bg-zinc-50 rounded-full border border-zinc-200">
          <img v-if="authStore.userPicture" :src="authStore.userPicture" class="w-6 h-6 rounded-full" alt="profile" />
          <div v-else class="w-6 h-6 bg-blue-100 text-blue-600 rounded-full flex items-center justify-center">
            <User class="size-4" />
          </div>
          <span class="text-sm font-medium text-zinc-700">{{ authStore.userName }}님</span>
        </div>

        <button 
          @click="handleLogout"
          class="p-2 text-zinc-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
          title="로그아웃"
        >
          <LogOut class="size-5" />
        </button>
      </div>
      
    </div>
  </header>
</template>

<script setup>
// 필요한 아이콘 추가 (User, LogOut)
import { PanelLeft, User, LogOut } from "lucide-vue-next";
import { useAuthStore } from '@/stores/auth'; // Pinia 스토어 임포트

defineProps(['activeTitle']);
// 💡 go-to-login 이벤트 추가
const emit = defineEmits(['toggle', 'go-to-login']); 

// 스토어 초기화
const authStore = useAuthStore();

// 로그아웃 처리 함수
const handleLogout = () => {
  if (confirm('로그아웃 하시겠습니까?')) {
    authStore.logout(); // Pinia 상태 초기화 (localStorage 포함)
    emit('go-to-login'); // 로그아웃 후 다시 로그인 화면으로 이동
  }
};
</script>