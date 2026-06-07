<template>
  <header
    class="flex h-[64px] items-center px-4 md:px-6 border-b border-zinc-200 dark:border-zinc-800 bg-white dark:bg-zinc-900 transition-colors duration-300">

    <div class="flex items-center gap-2 md:gap-4">
      <button @click="$emit('toggle')"
        class="p-1.5 hover:bg-zinc-100 dark:hover:bg-zinc-800 rounded-md transition-colors text-zinc-500 dark:text-zinc-400">
        <PanelLeft class="size-[18px]" />
      </button>

      <div class="h-6 w-[1px] bg-zinc-200 dark:bg-zinc-800 hidden md:block" />

      <h1 class="text-xs md:text-sm font-extrabold text-zinc-900 dark:text-zinc-100 tracking-tight uppercase truncate">
        {{ activeTitle === 'Home' ? 'Dashboard' : activeTitle }}
      </h1>
    </div>

    <div class="ml-auto flex items-center gap-2 md:gap-3">

      <button v-if="!authStore.isLoggedIn" @click="$emit('go-to-login')"
        class="px-3 py-1.5 md:px-4 md:py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs md:text-sm font-bold rounded-lg transition-colors shadow-sm">
        로그인
      </button>

      <div v-else class="flex items-center gap-1 md:gap-3">
        <div class="flex items-center gap-2">
          <div
            class="size-7 md:size-8 rounded-full bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 flex items-center justify-center font-bold overflow-hidden border border-blue-100 dark:border-blue-900/50">
            <img v-if="authStore.userPicture" 
     :src="authStore.userPicture" 
     class="size-full object-cover" 
     referrerpolicy="no-referrer" 
     @error="authStore.userPicture = null" />
            <span v-else class="text-xs md:text-sm">{{ authStore.userName ? authStore.userName.charAt(0) : 'U' }}</span>
          </div>
          <!-- 💡 수정: 좁은 모바일 화면에서는 이름을 숨기고 프로필 사진만 보여줌 -->
          <span class="hidden md:inline-block text-sm font-bold text-zinc-700 dark:text-zinc-300">{{ authStore.userName }}님</span>
        </div>

        <button @click="handleLogoutClick"
          class="p-1.5 md:p-2 text-zinc-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-lg transition-colors"
          title="로그아웃">
          <LogOut class="size-4 md:size-5" />
        </button>

        <Teleport to="body">
          <div v-if="showLogoutModal"
            class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-black/60 backdrop-blur-sm animate-fade-in-up">
            <!-- 💡 수정: 모바일 모달 여백 조절 (p-6) -->
            <div
              class="bg-white dark:bg-zinc-900 p-6 md:p-8 rounded-2xl md:rounded-3xl shadow-2xl max-w-sm w-full text-center border border-transparent dark:border-zinc-800">

              <div
                class="size-14 md:size-16 bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 rounded-full flex items-center justify-center mx-auto mb-4 md:mb-5 shadow-inner">
                <LogOut class="size-7 md:size-8" />
              </div>

              <h3 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 mb-2">로그아웃 하시겠습니까?</h3>
              <p class="text-sm md:text-[0.95rem] text-zinc-500 dark:text-zinc-400 mb-6 md:mb-8 leading-relaxed">
                안전하게 세션을 종료하고<br>로그인 화면으로 돌아갑니다.
              </p>

              <div class="flex gap-3">
                <button @click="showLogoutModal = false"
                  class="flex-1 py-3 md:py-3.5 bg-zinc-100 dark:bg-zinc-800 hover:bg-zinc-200 dark:hover:bg-zinc-700 text-zinc-600 dark:text-zinc-300 rounded-xl text-sm md:text-base font-bold transition-all">
                  취소
                </button>
                <button @click="handleLogout"
                  class="flex-1 py-3 md:py-3.5 bg-red-600 hover:bg-red-700 text-white rounded-xl text-sm md:text-base font-bold transition-all shadow-md dark:shadow-none">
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
  if (typeof activeItem !== 'undefined') {
    emit('go-to-login'); // 로그아웃 후 다시 로그인 화면으로 이동
  }
};
</script>