<template>
  <div
    class="w-10 h-10 bg-slate-800 text-white rounded-xl flex items-center justify-center font-bold text-sm shadow-inner uppercase">
    {{ initials }}
  </div>
</template>

<script setup>
import { computed } from 'vue';
const props = defineProps(['name']);
const initials = computed(() => props.name ? props.name.substring(0, 2) : '??');
</script>