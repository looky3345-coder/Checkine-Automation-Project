<template>
  <div class="max-w-5xl mx-auto space-y-8 animate-fade-in-up">
    <div>
      <h1 class="text-2xl font-bold text-zinc-800">Analytics</h1>
      <p class="text-sm text-zinc-500 mt-1">나의 근무 패턴과 성실도를 데이터로 확인하세요.</p>
    </div>

    <div v-if="stats" class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div v-for="(val, label) in summaryItems" :key="label" class="bg-white border border-zinc-200 p-5 rounded-2xl shadow-sm">
        <p class="text-[11px] font-bold text-zinc-400 uppercase tracking-wider mb-2">{{ label }}</p>
        <p class="text-2xl font-black text-zinc-900">{{ val }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
      
      <div class="lg:col-span-2 bg-white border border-zinc-200 rounded-3xl p-8 shadow-sm">
        <h3 class="text-lg font-bold text-zinc-800 mb-2">최근 근무 시간 트렌드</h3>
        <p class="text-xs text-zinc-400 mb-8">마우스를 올리면 상세 시간을 확인할 수 있습니다.</p>
        
        <div class="flex items-end justify-around h-56 border-b border-zinc-100 pb-2 mt-4">
          <div v-for="item in stats?.chart_data" :key="item.date" class="w-12 sm:w-16 flex flex-col items-center justify-end h-full gap-2 group cursor-pointer">
            <span class="text-[11px] font-bold text-blue-600 opacity-0 group-hover:opacity-100 transition-opacity">
              {{ item.hours }}h
            </span>
            <div class="w-full bg-violet-500 rounded-t-lg transition-all duration-300 group-hover:bg-blue-600"
                 :style="{ height: `${Math.max((item.hours / 15) * 100, 2)}%` }">
            </div>
            <span class="text-[11px] font-medium text-zinc-400">{{ item.date }}</span>
          </div>
        </div>
      </div>

      <div class="bg-indigo-50 border border-indigo-100 rounded-3xl p-8 shadow-sm relative overflow-hidden flex flex-col justify-center min-h-[300px]">
        <Sparkles class="absolute top-6 right-6 size-10 text-indigo-200 opacity-50" />
        
        <h3 class="text-lg font-bold text-indigo-900 mb-4 flex items-center gap-2 z-10">
          <Sparkles class="size-5 text-indigo-600" />
          AI 종합 리포트
        </h3>
        
        <div v-if="!stats?.ai_report" class="flex-1 flex flex-col items-center justify-center space-y-3 z-10 animate-pulse my-4">
           <div class="size-8 border-4 border-indigo-200 border-t-indigo-600 rounded-full animate-spin"></div>
           <p class="text-sm font-bold text-indigo-400">데이터 기반 종합 분석 중...</p>
        </div>

        <p v-else class="text-[0.95rem] text-indigo-800 leading-relaxed font-medium break-keep z-10 animate-fade-in-up">
          "{{ stats.ai_report }}"
        </p>
        
        <button class="mt-auto w-full py-3 bg-white hover:bg-indigo-100 text-indigo-700 border border-indigo-200 rounded-xl text-sm font-bold transition-all z-10 shadow-sm">
          상세 분석 리포트 다운로드
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue';
import { Sparkles } from 'lucide-vue-next';

const stats = ref(null);
const userId = localStorage.getItem('user_id');

const summaryItems = computed(() => ({
  '이번 달 출석': `${stats.value?.summary.total_days || 0}일`,
  '평균 출근 시간': stats.value?.summary.avg_check_in || '--:--',
  '총 근무 시간': `${stats.value?.summary.total_work_hours || 0}시간`,
  '일평균 근무': `${stats.value?.summary.avg_work_hours || 0}시간`
}));

onMounted(async () => {
  if (!userId) return;
  const res = await fetch(`http://localhost:8000/api/attendance/stats/${userId}`);
  stats.value = await res.json();
});
</script>