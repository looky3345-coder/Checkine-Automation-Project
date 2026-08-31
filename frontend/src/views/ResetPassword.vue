<template>
  <div class="min-h-[100dvh] flex items-center justify-center p-4 bg-white dark:bg-zinc-950">
    <div class="w-full max-w-md mx-auto bg-white dark:bg-zinc-800 p-6 md:p-8 rounded-2xl md:rounded-3xl shadow-[0_8px_30px_rgb(0,0,0,0.04)] dark:shadow-[0_8px_30px_rgb(0,0,0,0.2)] border border-zinc-100 dark:border-zinc-700 animate-fade-in-up">

      <div class="text-center mb-6">
        <div class="size-12 bg-blue-600 rounded-xl flex items-center justify-center mx-auto mb-3 shadow-lg shadow-blue-200 dark:shadow-blue-900/20">
          <img src="@/assets/logo-checkine.png" alt="Checkine Logo" class="size-full object-cover scale-125" />
        </div>
        <h2 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100">비밀번호 재설정</h2>
        <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1">새로운 비밀번호를 입력해주세요.</p>
      </div>

      <div v-if="isExpired" class="text-center space-y-4">
        <div class="bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 border border-red-100 dark:border-red-800/50 rounded-xl p-4 text-sm font-bold">
          만료된 링크입니다. 비밀번호 찾기를 다시 요청해주세요.
        </div>
        <a href="/" class="block w-full py-3 bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 rounded-xl font-bold text-center transition-all">
          로그인으로 돌아가기
        </a>
      </div>

      <div v-else-if="isSuccess" class="text-center space-y-4">
        <div class="size-16 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 rounded-full flex items-center justify-center mx-auto shadow-inner">
          <CheckCircle2 class="size-8" />
        </div>
        <h3 class="text-lg font-bold text-zinc-800 dark:text-zinc-100">비밀번호 변경 완료!</h3>
        <p class="text-sm text-zinc-500 dark:text-zinc-400">새 비밀번호로 로그인해주세요.</p>
        <a href="/" class="block w-full py-3 bg-zinc-900 dark:bg-white text-white dark:text-zinc-900 rounded-xl font-bold text-center transition-all">
          로그인하러 가기
        </a>
      </div>

      <form v-else @submit.prevent="handleSubmit" class="space-y-4">
        <div class="space-y-1.5">
          <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1">새 비밀번호</label>
          <div class="relative">
            <Lock class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500" />
            <input v-model="newPassword" type="password" placeholder="••••••••" required minlength="6"
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
          </div>
        </div>

        <div class="space-y-1.5">
          <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase px-1">비밀번호 확인</label>
          <div class="relative">
            <Lock class="absolute left-3.5 top-1/2 -translate-y-1/2 size-4 text-zinc-400 dark:text-zinc-500" />
            <input v-model="confirmPassword" type="password" placeholder="••••••••" required
              class="w-full pl-10 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 rounded-xl text-[16px] md:text-base focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all"
              :class="confirmPassword && newPassword !== confirmPassword ? 'border-red-400 focus:border-red-400 focus:ring-red-100' : ''" />
          </div>
          <p v-if="confirmPassword && newPassword !== confirmPassword" class="text-xs text-red-500 px-1">비밀번호가 일치하지 않습니다.</p>
        </div>

        <div v-if="errorMsg" class="p-3 rounded-xl bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400 border border-red-100 dark:border-red-800/50 text-sm font-bold">
          {{ errorMsg }}
        </div>

        <button type="submit" :disabled="isLoading || newPassword !== confirmPassword"
          class="w-full py-3 mt-2 bg-zinc-900 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl font-bold flex items-center justify-center gap-2 transition-all disabled:opacity-70 shadow-md">
          <Loader2 v-if="isLoading" class="size-4 animate-spin" />
          <span v-else>비밀번호 변경하기</span>
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Lock, Loader2, CheckCircle2 } from 'lucide-vue-next';
import http from '@/api/axios';

const token = ref('');
const newPassword = ref('');
const confirmPassword = ref('');
const isLoading = ref(false);
const isSuccess = ref(false);
const isExpired = ref(false);
const errorMsg = ref('');

onMounted(() => {
  const params = new URLSearchParams(window.location.search);
  token.value = params.get('token') || '';
  if (!token.value) isExpired.value = true;
});

const handleSubmit = async () => {
  if (newPassword.value !== confirmPassword.value) return;
  isLoading.value = true;
  errorMsg.value = '';
  try {
    await http.post('/api/auth/reset-password', {
      token: token.value,
      new_password: newPassword.value,
    });
    isSuccess.value = true;
  } catch (error) {
    const detail = error.response?.data?.detail;
    errorMsg.value = detail || '오류가 발생했습니다. 다시 시도해주세요.';
    if (detail?.includes('만료')) isExpired.value = true;
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.4s ease-out forwards;
}
@keyframes fadeInUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
