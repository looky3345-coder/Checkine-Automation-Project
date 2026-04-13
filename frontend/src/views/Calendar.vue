<template>
  <div class="max-w-5xl mx-auto space-y-6 animate-fade-in-up">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-zinc-800">Attendance Calendar</h1>
        <p class="text-sm text-zinc-500 mt-1">월별 근태 기록과 AI 분석 리포트를 확인하세요.</p>
      </div>
      
      <div class="flex items-center gap-4 bg-white border border-zinc-200 p-1.5 rounded-xl shadow-sm">
        <button @click="changeMonth(-1)" class="p-2 hover:bg-zinc-100 rounded-lg transition-colors">
          <ChevronLeft class="size-5 text-zinc-600" />
        </button>
        <span class="text-lg font-bold text-zinc-800 min-w-[120px] text-center">
          {{ currentYear }}년 {{ currentMonth.toString().padStart(2, '0') }}월
        </span>
        <button @click="changeMonth(1)" class="p-2 hover:bg-zinc-100 rounded-lg transition-colors">
          <ChevronRight class="size-5 text-zinc-600" />
        </button>
      </div>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-7 gap-6">
      <div class="lg:col-span-4 bg-white border border-zinc-200 rounded-2xl p-6 shadow-sm">
        <div class="grid grid-cols-7 mb-4">
          <div v-for="day in ['일', '월', '화', '수', '목', '금', '토']" :key="day" 
               class="text-center text-xs font-bold text-zinc-400 uppercase tracking-wider py-2">
            {{ day }}
          </div>
        </div>

        <div class="grid grid-cols-7 gap-1">
          <div v-for="n in firstDayOfMonth" :key="'empty-'+n" class="aspect-square"></div>
          
          <div v-for="date in daysInMonth" :key="date" 
               @click="selectDate(date)"
               class="aspect-square flex flex-col items-center justify-center relative rounded-xl cursor-pointer transition-all hover:bg-blue-50 group"
               :class="[
                 isToday(date) ? 'bg-zinc-50 border border-zinc-100' : '',
                 selectedDate === date ? 'ring-2 ring-blue-500 bg-blue-50' : ''
               ]">
            <span class="text-sm font-medium" :class="selectedDate === date ? 'text-blue-600' : 'text-zinc-700'">
              {{ date }}
            </span>
            <div v-if="hasRecord(date)" class="mt-1 size-1.5 rounded-full bg-blue-500"></div>
          </div>
        </div>
      </div>

      <div class="lg:col-span-3 space-y-4">
        <div class="bg-white border border-zinc-200 rounded-2xl p-6 shadow-sm h-full flex flex-col">
          <h3 class="font-bold text-zinc-800 flex items-center gap-2 mb-6">
            <CalendarIcon class="size-5 text-blue-500" />
            {{ currentYear }}-{{ currentMonth.toString().padStart(2, '0') }}-{{ selectedDate.toString().padStart(2, '0') }} 기록
          </h3>

          <div v-if="currentRecord" class="space-y-6 flex-1">
            <div class="grid grid-cols-2 gap-4">
              <div class="bg-zinc-50 p-4 rounded-xl border border-zinc-100 text-center">
                <p class="text-[11px] font-bold text-zinc-400 uppercase mb-1">출근 시간</p>
                <p class="text-xl font-bold text-zinc-800">{{ currentRecord.check_in_time }}</p>
              </div>
              <div class="bg-zinc-50 p-4 rounded-xl border border-zinc-100 text-center">
                <p class="text-[11px] font-bold text-zinc-400 uppercase mb-1">퇴근 시간</p>
                <p class="text-xl font-bold text-zinc-800">{{ currentRecord.check_out_time || '--:--' }}</p>
              </div>
            </div>

            <div class="space-y-3">
              <div v-if="currentRecord.check_in_message" class="p-4 bg-indigo-50/50 border border-indigo-100 rounded-xl relative">
                <Sparkles class="size-4 text-indigo-500 absolute top-3 right-3" />
                <p class="text-xs font-bold text-indigo-900 mb-1">출근 분석</p>
                <p class="text-sm text-indigo-800 leading-relaxed">{{ currentRecord.check_in_message }}</p>
              </div>
              <div v-if="currentRecord.check_out_message" class="p-4 bg-emerald-50/50 border border-emerald-100 rounded-xl relative">
                <Sparkles class="size-4 text-emerald-500 absolute top-3 right-3" />
                <p class="text-xs font-bold text-emerald-900 mb-1">퇴근 분석</p>
                <p class="text-sm text-emerald-800 leading-relaxed">{{ currentRecord.check_out_message }}</p>
              </div>
            </div>
          </div>

          <div v-else class="flex-1 flex flex-col items-center justify-center text-zinc-400 space-y-2 opacity-60">
            <FileX class="size-10" />
            <p class="text-sm">기록이 없는 날짜입니다.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { ChevronLeft, ChevronRight, Calendar as CalendarIcon, Sparkles, User, FileX } from 'lucide-vue-next';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const userId = localStorage.getItem('user_id');

const currentYear = ref(new Date().getFullYear());
const currentMonth = ref(new Date().getMonth() + 1);
const selectedDate = ref(new Date().getDate());
const monthlyRecords = ref([]);

// 달력 격자 렌더링용 계산 로직
const firstDayOfMonth = computed(() => new Date(currentYear.value, currentMonth.value - 1, 1).getDay());
const daysInMonth = computed(() => new Date(currentYear.value, currentMonth.value, 0).getDate());

// 현재 선택된 날짜의 데이터 객체 찾기
const currentRecord = computed(() => {
  const dateStr = `${currentYear.value}-${currentMonth.value.toString().padStart(2, '0')}-${selectedDate.value.toString().padStart(2, '0')}`;
  return monthlyRecords.value.find(r => r.date === dateStr);
});

// 백엔드 API에서 해당 연/월 데이터 가져오기
const fetchRecords = async () => {
  if (!userId) return;
  try {
    const res = await fetch(`${API_BASE_URL}/api/attendance/calendar/${userId}?year=${currentYear.value}&month=${currentMonth.value.toString().padStart(2, '0')}`);
    const data = await res.json();
    monthlyRecords.value = data.records;
  } catch (error) {
    console.error("캘린더 데이터 로딩 실패:", error);
  }
};

// 특정 날짜에 데이터가 있는지 확인 (보라색 점 표시용)
const hasRecord = (date) => {
  const dateStr = `${currentYear.value}-${currentMonth.value.toString().padStart(2, '0')}-${date.toString().padStart(2, '0')}`;
  return monthlyRecords.value.some(r => r.date === dateStr);
};

const selectDate = (date) => { selectedDate.value = date; };

const changeMonth = (diff) => {
  currentMonth.value += diff;
  if (currentMonth.value > 12) {
    currentMonth.value = 1;
    currentYear.value++;
  } else if (currentMonth.value < 1) {
    currentMonth.value = 12;
    currentYear.value--;
  }
};

const isToday = (date) => {
  const today = new Date();
  return today.getFullYear() === currentYear.value && 
         today.getMonth() + 1 === currentMonth.value && 
         today.getDate() === date;
};

watch([currentYear, currentMonth], () => { fetchRecords(); });

onMounted(() => { fetchRecords(); });
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
@keyframes fadeInUp {
  0% { opacity: 0; transform: translateY(20px); }
  100% { opacity: 1; transform: translateY(0); }
}
</style>