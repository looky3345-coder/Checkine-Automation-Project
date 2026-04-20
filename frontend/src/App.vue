<template>
  <router-view />
</template>

<script setup>
  import { onMounted } from 'vue';
  import { useAuthStore } from '@/stores/auth';

  const authStore = useAuthStore();

  onMounted(() => {
    // 💡 앱이 로드될 때 저장된 테마를 불러와서 HTML에 적용합니다.
    authStore.initTheme();
  });
</script>

<style>
/* 전역으로 적용할 기본 폰트나 여백 리셋 등은 여기에 남겨두어도 좋습니다 */
body {
  font-family: 'Pretendard', sans-serif;
  background-color: #f4f7f6;
}
</style>