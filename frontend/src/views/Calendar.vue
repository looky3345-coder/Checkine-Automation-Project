<template>
  <!-- 💡 수정 1: 모바일에서는 전체 세로 여백을 살짝 줄임 (space-y-4) -->
  <div class="max-w-5xl mx-auto space-y-4 md:space-y-6 animate-fade-in-up">
    
    <!-- 💡 수정 2: 모바일에서는 제목과 달력 조작 버튼이 위아래로 나뉘도록 flex-col 적용 -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors tracking-tight">근태 캘린더</h1>
        <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">월별 근태 기록과 AI 분석 리포트를 확인하세요.</p>
      </div>

      <!-- 💡 수정 3: 달력 넘기기 버튼을 모바일에서는 꽉 차게(w-full), 버튼 사이 간격 최적화 -->
      <div
        class="flex items-center justify-between w-full sm:w-auto gap-2 md:gap-4 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-1 md:p-1.5 rounded-xl md:rounded-2xl shadow-sm transition-colors">
        <button @click="changeMonth(-1)"
          class="p-2 hover:bg-zinc-100 dark:hover:bg-zinc-700 rounded-lg transition-colors">
          <ChevronLeft class="size-4 md:size-5 text-zinc-600 dark:text-zinc-400" />
        </button>
        <span class="text-base md:text-lg font-bold text-zinc-800 dark:text-zinc-100 min-w-[100px] md:min-w-[120px] text-center transition-colors">
          {{ currentYear }}년 {{ currentMonth.toString().padStart(2, '0') }}월
        </span>
        <button @click="changeMonth(1)"
          class="p-2 hover:bg-zinc-100 dark:hover:bg-zinc-700 rounded-lg transition-colors">
          <ChevronRight class="size-4 md:size-5 text-zinc-600 dark:text-zinc-400" />
        </button>
      </div>
    </div>

    <!-- 💡 수정 4: 모바일에서는 위아래 간격 축소 (gap-4) -->
    <div class="grid grid-cols-1 lg:grid-cols-7 gap-4 md:gap-6">
      
      <!-- 달력 영역 -->
      <div
        class="lg:col-span-4 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl p-3 md:p-6 shadow-sm transition-colors">
        <div class="grid grid-cols-7 mb-2 md:mb-4">
          <div v-for="(day, i) in ['일', '월', '화', '수', '목', '금', '토']" :key="day"
            class="text-center text-[10px] md:text-xs font-bold uppercase tracking-wider py-1 md:py-2 transition-colors"
            :class="i === 0 ? 'text-red-400 dark:text-red-400' : i === 6 ? 'text-blue-400 dark:text-blue-400' : 'text-zinc-400 dark:text-zinc-500'">
            {{ day }}
          </div>
        </div>

        <div class="grid grid-cols-7 gap-1">
          <div v-for="n in firstDayOfMonth" :key="'empty-' + n" class="aspect-square"></div>

          <div v-for="date in daysInMonth" :key="date" @click="selectDate(date)"
            class="aspect-square flex flex-col items-center justify-center relative rounded-lg md:rounded-xl cursor-pointer transition-all hover:bg-blue-50 dark:hover:bg-blue-900/30 group"
            :class="[
              isToday(date) ? 'bg-zinc-50 dark:bg-zinc-700/50 border border-zinc-100 dark:border-zinc-600' : '',
              selectedDate === date ? 'ring-2 ring-blue-500 bg-blue-50 dark:bg-blue-900/40' : ''
            ]">
            <span class="text-xs md:text-sm font-medium transition-colors"
              :class="selectedDate === date ? 'text-blue-600 dark:text-blue-400' : getDayOfWeek(date) === 0 ? 'text-red-400 dark:text-red-400' : getDayOfWeek(date) === 6 ? 'text-blue-400 dark:text-blue-400' : 'text-zinc-700 dark:text-zinc-300'">
              {{ date }}
            </span>
            <div class="mt-0.5 md:mt-1 flex gap-0.5 items-center justify-center">
              <template v-if="hasRecord(date)">
                <div class="size-1 md:size-1.5 rounded-full bg-blue-500 dark:bg-blue-400"></div>
                <div v-if="getRecord(date)?.is_late" class="size-1 md:size-1.5 rounded-full bg-red-400 dark:bg-red-500"></div>
                <div v-if="getRecord(date)?.is_early_leave" class="size-1 md:size-1.5 rounded-full bg-amber-400 dark:bg-amber-500"></div>
              </template>
              <div v-if="hasLeave(date)" class="size-1 md:size-1.5 rounded-full bg-emerald-500 dark:bg-emerald-400"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- 상세 기록 영역 -->
      <div class="lg:col-span-3 space-y-4">
        <div
          class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl p-5 md:p-6 shadow-sm h-full flex flex-col transition-colors">
          <h3 class="text-sm md:text-base font-bold text-zinc-800 dark:text-zinc-100 flex items-center gap-2 mb-4 md:mb-6 transition-colors">
            <CalendarIcon class="size-4 md:size-5 text-blue-500 dark:text-blue-400" />
            {{ currentYear }}-{{ currentMonth.toString().padStart(2, '0') }}-{{ selectedDate.toString().padStart(2, '0') }} 기록
            <div class="ml-auto flex gap-1">
              <span v-if="currentRecord?.status === 'WORKING'"
                class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-100 dark:bg-emerald-900/40 text-emerald-600 dark:text-emerald-400 animate-pulse">
                업무 중
              </span>
              <span v-if="currentRecord?.is_late"
                class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-red-100 dark:bg-red-900/40 text-red-600 dark:text-red-400">
                지각
              </span>
              <span v-if="currentRecord?.is_early_leave"
                class="text-[10px] font-bold px-2 py-0.5 rounded-full bg-amber-100 dark:bg-amber-900/40 text-amber-600 dark:text-amber-400">
                조퇴
              </span>
            </div>
          </h3>

          <div v-if="currentRecord" class="space-y-4 md:space-y-6 flex-1">
            <div class="grid grid-cols-2 gap-3 md:gap-4">
              <div
                class="bg-zinc-50 dark:bg-zinc-800/80 p-3 md:p-4 rounded-xl border border-zinc-100 dark:border-zinc-700 text-center transition-colors">
                <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase mb-1">출근 시간</p>
                <p class="text-lg md:text-xl font-bold text-zinc-800 dark:text-zinc-100">{{ currentRecord.check_in_time }}</p>
              </div>
              <div
                class="bg-zinc-50 dark:bg-zinc-800/80 p-3 md:p-4 rounded-xl border border-zinc-100 dark:border-zinc-700 text-center transition-colors">
                <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase mb-1">퇴근 시간</p>
                <p class="text-lg md:text-xl font-bold text-zinc-800 dark:text-zinc-100">{{ currentRecord.check_out_time || '--:--' }}</p>
              </div>
            </div>

            <div v-if="currentRecord.status === 'DONE' && currentRecord.work_seconds"
              class="bg-zinc-50 dark:bg-zinc-800/80 p-3 md:p-4 rounded-xl border border-zinc-100 dark:border-zinc-700 text-center transition-colors">
              <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase mb-1">총 근무 시간</p>
              <p class="text-lg md:text-xl font-bold text-zinc-800 dark:text-zinc-100">{{ formatWorkTime(currentRecord.work_seconds) }}</p>
            </div>

            <!-- 💡 수정 7: AI 분석 메시지 박스 패딩 및 텍스트 밸런스 조정 -->
            <div class="space-y-3">
              <div v-if="currentRecord.check_in_message"
                class="p-3 md:p-4 bg-indigo-50/50 dark:bg-indigo-900/20 border border-indigo-100 dark:border-indigo-800/50 rounded-xl relative transition-colors">
                <Sparkles class="size-3 md:size-4 text-indigo-500 dark:text-indigo-400 absolute top-3 md:top-4 right-3 md:right-4" />
                <p class="text-[10px] md:text-xs font-bold text-indigo-900 dark:text-indigo-300 mb-1">출근 분석</p>
                <p class="text-xs md:text-sm text-indigo-800 dark:text-indigo-200/80 leading-relaxed">{{ currentRecord.check_in_message }}</p>
              </div>
              <div v-if="currentRecord.check_out_message"
                class="p-3 md:p-4 bg-emerald-50/50 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-800/50 rounded-xl relative transition-colors">
                <Sparkles class="size-3 md:size-4 text-emerald-500 dark:text-emerald-400 absolute top-3 md:top-4 right-3 md:right-4" />
                <p class="text-[10px] md:text-xs font-bold text-emerald-900 dark:text-emerald-300 mb-1">퇴근 분석</p>
                <p class="text-xs md:text-sm text-emerald-800 dark:text-emerald-200/80 leading-relaxed">{{ currentRecord.check_out_message }}</p>
              </div>
            </div>
          </div>

          <!-- 기록 없음 영역 -->
          <div v-else
            class="flex-1 flex flex-col items-center justify-center text-zinc-400 dark:text-zinc-500 space-y-2 opacity-60 py-10 transition-colors">
            <FileX class="size-8 md:size-10" />
            <p class="text-xs md:text-sm">기록이 없는 날짜입니다.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue';
import { ChevronLeft, ChevronRight, Calendar as CalendarIcon, Sparkles, User, FileX } from 'lucide-vue-next';
import { useAuthStore } from "@/stores/auth"; // ✅ 일관성을 위해 추가
import http from '@/api/axios';

const authStore = useAuthStore();

// ✅ 수정: 다른 페이지와 마찬가지로 Store에서 먼저 가져오고 없으면 로컬스토리지 확인
const userId = computed(() => authStore.userId || localStorage.getItem('user_id'));

const currentYear = ref(new Date().getFullYear());
const currentMonth = ref(new Date().getMonth() + 1);
const selectedDate = ref(new Date().getDate());
const monthlyRecords = ref([]);
const approvedLeaves = ref([]);

// 💡 날짜 문자열(YYYY-MM-DD)을 만드는 로직이 중복되어 함수로 분리했습니다.
const formatDateStr = (date) => {
  const mm = currentMonth.value.toString().padStart(2, '0');
  const dd = date.toString().padStart(2, '0');
  return `${currentYear.value}-${mm}-${dd}`;
};

// 달력 격자 렌더링용 계산 로직
const firstDayOfMonth = computed(() => new Date(currentYear.value, currentMonth.value - 1, 1).getDay());
const daysInMonth = computed(() => new Date(currentYear.value, currentMonth.value, 0).getDate());

// 현재 선택된 날짜의 데이터 객체 찾기
const currentRecord = computed(() => {
  const dateStr = formatDateStr(selectedDate.value);
  return monthlyRecords.value.find(r => r.date === dateStr);
});

// 백엔드 API에서 해당 연/월 데이터 가져오기
const fetchRecords = async () => {
  if (!userId.value) return; // ✅ .value 추가
  try {
    const res = await http.get(`/api/attendance/calendar/${userId.value}`, {
      params: {
        year: currentYear.value,
        month: currentMonth.value.toString().padStart(2, '0')
      }
    });
    // Axios는 이미 JSON 파싱이 완료된 데이터를 res.data에 담고 있습니다.
    monthlyRecords.value = res.data.records;
  } catch (error) {
    // ✅ 에러 로그에 서버 응답 메시지도 포함하면 디버깅이 편해집니다.
    const errorMsg = error.response?.data?.detail || "데이터 로딩 실패";
    console.error("캘린더 데이터 로딩 실패:", errorMsg);
  }
};

// 특정 날짜에 데이터가 있는지 확인 (보라색 점 표시용)
const hasRecord = (date) => {
  return monthlyRecords.value.some(r => r.date === formatDateStr(date));
};

const getRecord = (date) => {
  return monthlyRecords.value.find(r => r.date === formatDateStr(date));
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
  const today = new Date();
  const isCurrent = today.getFullYear() === currentYear.value && today.getMonth() + 1 === currentMonth.value;
  selectedDate.value = isCurrent ? today.getDate() : 1;
};

const isToday = (date) => {
  const today = new Date();
  return today.getFullYear() === currentYear.value &&
    today.getMonth() + 1 === currentMonth.value &&
    today.getDate() === date;
};

const getDayOfWeek = (date) => {
  return new Date(currentYear.value, currentMonth.value - 1, date).getDay();
};

const formatWorkTime = (seconds) => {
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  if (h === 0) return `${m}분`;
  if (m === 0) return `${h}시간`;
  return `${h}시간 ${m}분`;
};

const fetchLeaves = async () => {
  try {
    const res = await http.get('/api/leave/my/approved');
    approvedLeaves.value = res.data;
  } catch { /* ignore */ }
};

const hasLeave = (date) => {
  const dateStr = formatDateStr(date);
  return approvedLeaves.value.some(l => l.start_date <= dateStr && dateStr <= l.end_date);
};

watch([currentYear, currentMonth], () => { fetchRecords(); });

onMounted(() => { fetchRecords(); fetchLeaves(); });
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

@keyframes fadeInUp {
  0% {
    opacity: 0;
    transform: translateY(20px);
  }

  100% {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
