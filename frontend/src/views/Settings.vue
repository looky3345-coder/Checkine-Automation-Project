<template>
  <!-- 💡 수정 1: 모바일에서 상하단 여백(py) 축소 -->
  <div class="max-w-2xl mx-auto animate-fade-in-up py-4 md:py-8 px-4">
    <div class="mb-6 md:mb-8">
      <!-- 💡 수정 2: 제목 및 설명 글자 크기 반응형 조절 -->
      <h2 class="text-2xl md:text-3xl font-bold text-zinc-800 dark:text-white transition-colors">설정</h2>
      <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 md:mt-2">앱 환경과 테마를 설정하세요.</p>
    </div>

    <!-- 💡 수정 3: 카드 모서리 둥글기 모바일 최적화 -->
    <div
      class="bg-white dark:bg-zinc-900 rounded-2xl md:rounded-3xl shadow-sm border border-zinc-100 dark:border-zinc-800 overflow-hidden transition-colors">
      
      <!-- 💡 수정 4: 카드 내부 패딩(p)을 모바일에서 줄여서 공간 확보 -->
      <div class="p-5 md:p-8 space-y-5 md:space-y-6">

        <div class="flex items-center justify-between pb-5 md:pb-6 border-b border-zinc-100 dark:border-zinc-800">
          <div class="flex items-center gap-3 md:gap-4">
            <!-- 💡 수정 5: 아이콘 크기 축소 및 shrink-0 추가 (화면이 좁아도 아이콘이 찌그러지지 않음) -->
            <div class="p-2.5 md:p-3 bg-zinc-50 dark:bg-zinc-800 rounded-xl md:rounded-2xl transition-colors shrink-0">
              <Moon v-if="authStore.isDarkMode" class="size-5 md:size-6 text-blue-500" />
              <Sun v-else class="size-5 md:size-6 text-orange-500" />
            </div>
            <div>
              <h3 class="text-base md:text-lg font-bold text-zinc-800 dark:text-white">다크 모드</h3>
              <!-- 💡 수정 6: 글씨 크기 축소 및 break-keep(단어 단위 줄바꿈) 적용 -->
              <p class="text-[11px] md:text-sm text-zinc-500 dark:text-zinc-400 break-keep">눈이 편안한 어두운 테마를 적용합니다.</p>
            </div>
          </div>

          <!-- 💡 수정 7: 토글 스위치는 터치 편의성을 위해 크기를 유지하되, 찌그러짐 방지(shrink-0) 추가 -->
          <button @click="authStore.toggleTheme"
            class="relative inline-flex h-7 w-12 shrink-0 items-center rounded-full transition-colors focus:outline-none"
            :class="authStore.isDarkMode ? 'bg-blue-600' : 'bg-zinc-200 dark:bg-zinc-700'">
            <span :class="authStore.isDarkMode ? 'translate-x-6' : 'translate-x-1'"
              class="inline-block size-5 transform rounded-full bg-white transition-transform shadow-sm">
            </span>
          </button>
        </div>

        <div class="flex items-center justify-between opacity-50">
          <div class="flex items-center gap-3 md:gap-4">
            <div class="p-2.5 md:p-3 bg-zinc-50 dark:bg-zinc-800 rounded-xl md:rounded-2xl shrink-0">
              <Bell class="size-5 md:size-6 text-zinc-400" />
            </div>
            <div>
              <h3 class="text-base md:text-lg font-bold text-zinc-800 dark:text-white">푸시 알림 (준비 중)</h3>
              <p class="text-[11px] md:text-sm text-zinc-500 dark:text-zinc-400 break-keep">근태 알림 수신 여부를 설정합니다.</p>
            </div>
          </div>
          <button disabled
            class="relative inline-flex h-7 w-12 shrink-0 items-center rounded-full bg-zinc-200 dark:bg-zinc-800 cursor-not-allowed">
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