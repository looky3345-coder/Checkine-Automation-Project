<template>
  <!-- <router-view>는 브라우저 주소에 따라 라우터가 알맞은 화면(Login.vue 등)을 
       가져와서 쏙 꽂아주는 '액자' 같은 역할을 합니다. -->
  <router-view />
</template>

<script setup>
// 이제 App.vue에서 개별 페이지(Login 등)를 직접 import 할 필요가 없습니다!
</script>

<style>
/* 전역으로 적용할 기본 폰트나 여백 리셋 등은 여기에 남겨두어도 좋습니다 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
body {
  font-family: 'Pretendard', sans-serif;
  background-color: #f4f7f6;
}
</style>