<template>
  <div class="max-w-2xl mx-auto animate-fade-in-up py-8 px-4">
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-zinc-800 dark:text-white transition-colors">설정</h2>
      <p class="text-zinc-500 dark:text-zinc-400 mt-2">앱 환경과 테마를 설정하세요.</p>
    </div>

    <div
      class="bg-white dark:bg-zinc-900 rounded-3xl shadow-sm border border-zinc-100 dark:border-zinc-800 overflow-hidden transition-colors">
      <div class="p-8 space-y-6">

        <div class="flex items-center justify-between pb-6 border-b border-zinc-100 dark:border-zinc-800">
          <div class="flex items-center gap-4">
            <div class="p-3 bg-zinc-50 dark:bg-zinc-800 rounded-2xl transition-colors">
              <Moon v-if="authStore.isDarkMode" class="size-6 text-blue-500" />
              <Sun v-else class="size-6 text-orange-500" />
            </div>
            <div>
              <h3 class="text-lg font-bold text-zinc-800 dark:text-white">다크 모드</h3>
              <p class="text-sm text-zinc-500 dark:text-zinc-400">눈이 편안한 어두운 테마를 적용합니다.</p>
            </div>
          </div>

          <button @click="authStore.toggleTheme"
            class="relative inline-flex h-7 w-12 items-center rounded-full transition-colors focus:outline-none"
            :class="authStore.isDarkMode ? 'bg-blue-600' : 'bg-zinc-200 dark:bg-zinc-700'">
            <span :class="authStore.isDarkMode ? 'translate-x-6' : 'translate-x-1'"
              class="inline-block size-5 transform rounded-full bg-white transition-transform shadow-sm">
            </span>
          </button>
        </div>

        <div class="flex items-center justify-between opacity-50">
          <div class="flex items-center gap-4">
            <div class="p-3 bg-zinc-50 dark:bg-zinc-800 rounded-2xl">
              <Bell class="size-6 text-zinc-400" />
            </div>
            <div>
              <h3 class="text-lg font-bold text-zinc-800 dark:text-white">푸시 알림 (준비 중)</h3>
              <p class="text-sm text-zinc-500 dark:text-zinc-400">근태 알림 수신 여부를 설정합니다.</p>
            </div>
          </div>
          <button disabled
            class="relative inline-flex h-7 w-12 items-center rounded-full bg-zinc-200 dark:bg-zinc-800 cursor-not-allowed">
            <span class="inline-block size-5 transform rounded-full bg-white translate-x-1"></span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth';
import { Moon, Sun, Bell } from 'lucide-vue-next';

const authStore = useAuthStore();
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