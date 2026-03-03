<!-- components/layout/Header.vue -->
<template>
  <header class="flex h-[64px] items-center gap-4 border-b border-zinc-200 bg-white px-6">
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
  </header>
</template>

<script setup>
import { PanelLeft } from "lucide-vue-next";
defineProps(['activeTitle']);
defineEmits(['toggle']);
</script>