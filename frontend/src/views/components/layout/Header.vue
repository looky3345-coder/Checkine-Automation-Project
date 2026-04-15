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
       <div class="flex items-center gap-2">
          <div class="size-8 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center font-bold overflow-hidden border border-blue-100">
            <img v-if="authStore.userPicture" :src="authStore.userPicture" class="size-full object-cover" />
            <span v-else>{{ authStore.userName.charAt(0) }}</span>
          </div>
          <span class="text-sm font-bold text-zinc-700">{{ authStore.userName }}님</span>
        </div> 
        

        <button 
          @click="handleLogoutClick"
          class="p-2 text-zinc-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors"
          title="로그아웃"
        >
          <LogOut class="size-5" />
        </button>
        <Teleport to="body">
  <div v-if="showLogoutModal" class="fixed inset-0 z-[100] flex items-center justify-center bg-zinc-900/40 backdrop-blur-sm animate-fade-in-up">
    <div class="bg-white p-8 rounded-3xl shadow-2xl max-w-sm w-full text-center mx-4">
      
      <div class="size-16 bg-red-50 text-red-600 rounded-full flex items-center justify-center mx-auto mb-5 shadow-inner">
        <LogOut class="size-8" />
      </div>
      
      <h3 class="text-2xl font-bold text-zinc-800 mb-2">로그아웃 하시겠습니까?</h3>
      <p class="text-[0.95rem] text-zinc-500 mb-8 leading-relaxed">
        안전하게 세션을 종료하고<br>로그인 화면으로 돌아갑니다.
      </p>
      
      <div class="flex gap-3">
        <button @click="showLogoutModal = false" 
                class="flex-1 py-3.5 bg-zinc-100 hover:bg-zinc-200 text-zinc-600 rounded-xl font-bold transition-all">
          취소
        </button>
        <button @click="handleLogout" 
                class="flex-1 py-3.5 bg-red-600 hover:bg-red-700 text-white rounded-xl font-bold transition-all shadow-md shadow-red-100">
          로그아웃
        </button>
      </div>
    </div>
  </div>
</Teleport>
      </div>
      
    </div>
  </header>
</template>

<script setup>
import { ref } from 'vue';
import { PanelLeft, User, LogOut } from "lucide-vue-next";
import { useAuthStore } from '@/stores/auth'; // Pinia 스토어 임포트

const showLogoutModal = ref(false);

defineProps(['activeTitle']);
// 💡 go-to-login 이벤트 추가
const emit = defineEmits(['toggle', 'go-to-login']); 

// 스토어 초기화
const authStore = useAuthStore();

const handleLogoutClick = () => {
  showLogoutModal.value = true;
};

// 로그아웃 처리 함수
const handleLogout = async () => {
  showLogoutModal.value = false;
  await authStore.logout(); // Pinia 상태 초기화 (localStorage 포함)
  if (typeof activeItem !== 'undefined'){
    emit('go-to-login'); // 로그아웃 후 다시 로그인 화면으로 이동
  }
};
</script>