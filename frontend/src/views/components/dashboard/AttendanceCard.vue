<template>
  <section
    class="lg:col-span-2 bg-white rounded-2xl p-8 border border-slate-200 shadow-sm flex flex-col justify-between">
    <div>
      <h1 class="text-2xl font-extrabold text-slate-800 mb-1">좋은 아침입니다, {{ userName }}님!</h1>
      <p class="text-slate-500 text-sm mb-8 flex items-center gap-1">
        <MapPin class="w-4 h-4" /> {{ location }}
      </p>

      <div class="flex flex-wrap gap-3">
        <button @click="$emit('checkIn')"
          class="bg-indigo-600 hover:bg-indigo-700 text-white px-10 py-4 rounded-xl font-bold transition-all shadow-lg shadow-indigo-200 active:scale-95">
          출근하기
        </button>
        <button @click="$emit('checkOut')"
          class="bg-white border border-slate-200 hover:bg-slate-50 text-slate-600 px-10 py-4 rounded-xl font-bold transition-all active:scale-95">
          퇴근하기
        </button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { MapPin } from 'lucide-vue-next';
defineProps(['userName', 'location']);
defineEmits(['checkIn', 'checkOut']);
</script>