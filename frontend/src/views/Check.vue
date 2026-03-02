<template>
  <div class="max-w-5xl mx-auto space-y-6">
    <div>
      <h1 class="text-2xl font-bold text-zinc-800">Attendance Check</h1>
      <p class="text-sm text-zinc-500 mt-1">오늘의 근태 상태를 기록하고 관리하세요.</p>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="md:col-span-2 bg-white border border-zinc-200 rounded-2xl p-8 shadow-sm flex flex-col items-center justify-center space-y-6">
        
        <div class="text-center">
          <p class="text-lg font-medium text-zinc-500">{{ currentDate }}</p>
          <p class="text-5xl font-bold text-zinc-800 tracking-tight mt-2">{{ currentTime }}</p>
        </div>

        <div class="flex items-center space-x-2 text-sm text-emerald-600 bg-emerald-50 px-3 py-1.5 rounded-full">
          <Wifi class="size-4" />
          <span class="font-medium">사내 네트워크 연결됨</span>
        </div>

        <div class="flex gap-4 w-full max-w-md mt-4">
          <button 
            @click="clockIn" 
            :disabled="status !== 'BEFORE_WORK' || isLoading"
            class="flex-1 py-4 rounded-xl font-bold text-lg transition-all flex items-center justify-center gap-2"
            :class="status === 'BEFORE_WORK' && !isLoading ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-md' : 'bg-zinc-100 text-zinc-400 cursor-not-allowed'"
          >
            <Loader2 v-if="isLoading && status === 'BEFORE_WORK'" class="size-5 animate-spin" />
            {{ isLoading && status === 'BEFORE_WORK' ? '분석 중...' : '출근하기' }}
          </button>
          
          <button 
            @click="clockOut" 
            :disabled="status !== 'WORKING' || isLoading"
            class="flex-1 py-4 rounded-xl font-bold text-lg transition-all flex items-center justify-center gap-2"
            :class="status === 'WORKING' && !isLoading ? 'bg-zinc-800 text-white hover:bg-zinc-900 shadow-md' : 'bg-zinc-100 text-zinc-400 cursor-not-allowed'"
          >
            <Loader2 v-if="isLoading && status === 'WORKING'" class="size-5 animate-spin" />
            {{ isLoading && status === 'WORKING' ? '분석 중...' : '퇴근하기' }}
          </button>
        </div>

        <div v-if="isLoading" class="w-full max-w-md mt-6 animate-pulse">
          <div class="bg-zinc-50 border border-zinc-100 rounded-2xl p-5 flex items-center gap-4">
            <div class="bg-zinc-200 p-2.5 rounded-xl shrink-0">
              <Sparkles class="size-5 text-zinc-300" />
            </div>
            <div class="flex-1 space-y-2">
              <div class="h-3 bg-zinc-200 rounded w-1/4"></div>
              <div class="h-3 bg-zinc-200 rounded w-full"></div>
            </div>
          </div>
        </div>

        <div v-if="checkInAiMessage && !isLoading" class="w-full max-w-md mt-6 text-left animate-fade-in-up">
          <div class="bg-indigo-50/80 border border-indigo-100 rounded-2xl p-5 shadow-sm relative overflow-hidden">
            <div class="absolute -right-4 -top-4 w-16 h-16 bg-indigo-200/50 rounded-full blur-xl"></div>
            <div class="relative z-10 flex items-start gap-4">
              <div class="bg-indigo-100 text-indigo-600 p-2.5 rounded-xl shrink-0 shadow-sm">
                <Sparkles class="size-5" />
              </div>
              <div>
                <h4 class="text-sm font-bold text-indigo-900 mb-1 tracking-tight">AI 출근 패턴 분석</h4>
                <p class="text-[0.95rem] text-indigo-800 leading-relaxed break-keep">
                  {{ checkInAiMessage }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <div v-if="checkOutAiMessage && !isLoading" class="w-full max-w-md mt-4 text-left animate-fade-in-up" style="animation-delay: 100ms;">
          <div class="bg-emerald-50/80 border border-emerald-100 rounded-2xl p-5 shadow-sm relative overflow-hidden">
            <div class="absolute -right-4 -top-4 w-16 h-16 bg-emerald-200/50 rounded-full blur-xl"></div>
            <div class="relative z-10 flex items-start gap-4">
              <div class="bg-emerald-100 text-emerald-600 p-2.5 rounded-xl shrink-0 shadow-sm">
                <Sparkles class="size-5" />
              </div>
              <div>
                <h4 class="text-sm font-bold text-emerald-900 mb-1 tracking-tight">AI 퇴근 패턴 분석</h4>
                <p class="text-[0.95rem] text-emerald-800 leading-relaxed break-keep">
                  {{ checkOutAiMessage }}
                </p>
              </div>
            </div>
          </div>
        </div>
        
        <div v-if="status === 'WORKING'" class="text-center animate-fade-in mt-6">
          <p class="text-sm text-zinc-500 mb-1">오늘 근무한 시간</p>
          <p class="text-3xl font-semibold text-blue-600 font-mono">{{ workDuration }}</p>
        </div>
      </div>
      
      <div class="bg-white border border-zinc-200 rounded-2xl p-6 shadow-sm flex flex-col space-y-4">
        <h3 class="font-semibold text-zinc-800 flex items-center gap-2">
          <User class="size-5" /> 오늘의 기록
        </h3>
        
        <div class="space-y-4 flex-1">
          <div class="flex justify-between items-center border-b border-zinc-100 pb-3">
            <span class="text-zinc-500">출근 시간</span>
            <span class="font-medium text-zinc-800" v-if="checkInTime">{{ checkInTime }}</span>
            <span class="text-zinc-300" v-else>--:--</span>
          </div>
          <div class="flex justify-between items-center border-b border-zinc-100 pb-3">
            <span class="text-zinc-500">퇴근 시간</span>
            <span class="font-medium text-zinc-800" v-if="checkOutTime">{{ checkOutTime }}</span>
            <span class="text-zinc-300" v-else>--:--</span>
          </div>
          <div class="flex justify-between items-center pb-3">
            <span class="text-zinc-500">현재 상태</span>
            <span class="px-2.5 py-1 text-xs font-semibold rounded-full"
                  :class="{
                    'bg-zinc-100 text-zinc-500': status === 'BEFORE_WORK',
                    'bg-blue-100 text-blue-700': status === 'WORKING',
                    'bg-emerald-100 text-emerald-700': status === 'DONE'
                  }">
              {{ statusText }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { Wifi, User, Sparkles, Loader2} from 'lucide-vue-next';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

// 시간 관련 상태
const currentTime = ref('');
const currentDate = ref('');
let timerInterval = null;

// 근태 상태: BEFORE_WORK, WORKING, DONE
const status = ref('BEFORE_WORK');
const checkInTime = ref(null);
const checkOutTime = ref(null);
const workSeconds = ref(0);
let workTimerInterval = null;

const checkInAiMessage = ref('');
const checkOutAiMessage = ref('');
const isLoading = ref(false);

// 💡 추가된 상태: 로그인한 유저 ID와 생성된 출석체크 ID
// 실제 환경에서는 로그인 후 localStorage 등에 저장된 값을 가져와야 합니다.
const userId = ref(localStorage.getItem('user_id') || null);
const attendanceId = ref(null); 

// 상태 텍스트
const statusText = computed(() => {
  const map = {
    'BEFORE_WORK': '출근 전',
    'WORKING': '업무 중',
    'DONE': '퇴근 완료'
  };
  return map[status.value];
});

// 근무 시간 포맷팅 (00:00:00)
const workDuration = computed(() => {
  const h = Math.floor(workSeconds.value / 3600).toString().padStart(2, '0');
  const m = Math.floor((workSeconds.value % 3600) / 60).toString().padStart(2, '0');
  const s = (workSeconds.value % 60).toString().padStart(2, '0');
  return `${h}:${m}:${s}`;
});

// 현재 시간 업데이트 함수 (UI 시계용)
const updateTime = () => {
  const now = new Date();
  currentDate.value = now.toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' });
  currentTime.value = now.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
};

// 1️⃣ 오늘 출석 상태 불러오기 (새로고침 시 데이터 유지)
const fetchTodayStatus = async () => {
  if (!userId.value) return;
  try {
    const res = await fetch(`${API_BASE_URL}/api/attendance/today/${userId.value}`);
    const data = await res.json();
    
    if (data.record) {
      status.value = data.status;
      attendanceId.value = data.record.id;
      
      const ciDate = new Date(data.record.check_in_time);
      checkInTime.value = ciDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
      
      // 💡 DB에서 출근 AI 메시지 복원
      if (data.record.check_in_message) checkInAiMessage.value = data.record.check_in_message;
      
      if (data.status === 'WORKING') {
        workSeconds.value = Math.floor((new Date() - ciDate) / 1000);
        workTimerInterval = setInterval(() => { workSeconds.value++; }, 1000);
      } else if (data.status === 'DONE') {
        const coDate = new Date(data.record.check_out_time);
        checkOutTime.value = coDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
        workSeconds.value = data.record.work_seconds;
        
        // 💡 DB에서 퇴근 AI 메시지 복원
        if (data.record.check_out_message) checkOutAiMessage.value = data.record.check_out_message;
      }
    }
  } catch (error) {
    console.error("출석 정보 불러오기 실패:", error);
  }
};

// 2️⃣ 출근 액션 (POST 요청)
const clockIn = async () => {
  try {
    isLoading.value = true; // loading start
    const res = await fetch(`${API_BASE_URL}/api/attendance/check-in`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId.value }) 
    });
    
    if (!res.ok) throw new Error(await res.text());
    
    const data = await res.json();
    const ciDate = new Date(data.record.check_in_time);
    
    // UI 업데이트
    checkInTime.value = ciDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
    status.value = 'WORKING';
    attendanceId.value = data.record.id; 
    workSeconds.value = 0;
    
    // ✨ 핵심: 백엔드에서 온 AI 메시지를 변수에 저장합니다!
    if (data.record.check_in_message) {
      checkInAiMessage.value = data.record.check_in_message;
    }
    workTimerInterval = setInterval(() => { workSeconds.value++; }, 1000);
    // alert("성공적으로 출근 처리되었습니다."); // 팝업 대신 화면에 예쁘게 띄울 거라 이건 지우거나 주석 처리해도 좋습니다!
    
  } catch (error) {
    alert("출근 처리 중 오류가 발생했습니다.");
    console.error(error);
  } finally {
    isLoading.value = false;
  }
};

// 3️⃣ 퇴근 액션 (PUT 요청)
const clockOut = async () => {
  if (!attendanceId.value) {
    alert("출근 기록을 찾을 수 없습니다.");
    return;
  }

  try {
    isLoading.value = true;
    const res = await fetch(`${API_BASE_URL}/api/attendance/check-out`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ attendance_id: attendanceId.value }) // Pydantic CheckOutRequest 규격
    });
    
    if (!res.ok) throw new Error(await res.text());
    
    const data = await res.json();
    const coDate = new Date(data.record.check_out_time);
    
    // UI 업데이트
    checkOutTime.value = coDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
    status.value = 'DONE';
    workSeconds.value = data.record.work_seconds; // 백엔드에서 계산된 정확한 초 반영
    if (data.record.check_out_message) {
      checkOutAiMessage.value = data.record.check_out_message;
    }
    // 타이머 종료
    if (workTimerInterval) clearInterval(workTimerInterval);
    alert("성공적으로 퇴근 처리되었습니다. 고생하셨습니다!");
    
  } catch (error) {
    alert("퇴근 처리 중 오류가 발생했습니다.");
    console.error(error);
  } finally {
    isLoading.value = false;
  }
};

// 라이프사이클 훅
onMounted(() => {
  const savedId = localStorage.getItem('user_id');
  if (savedId) {
    userId.value = parseInt(savedId); // 꺼낸 ID를 변수에 할당!
    console.log("현재 로그인된 유저 ID:", userId.value);
    fetchTodayStatus(); // 해당 유저의 오늘 기록 불러오기
  } else {
    alert("로그인이 필요합니다.");
    router.push('/login');
  }
  updateTime();
  timerInterval = setInterval(updateTime, 1000);
  fetchTodayStatus(); // 컴포넌트 마운트 시 오늘 상태 DB에서 불러오기
});

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval);
  if (workTimerInterval) clearInterval(workTimerInterval);
});
</script>

<style scoped>
.animate-fade-in {
  animation: fadeIn 0.5s ease-in-out;
}
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 💡 새로 추가된 부드러운 등장 애니메이션 */
.animate-fade-in-up {
  animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}
@keyframes fadeInUp {
  0% { opacity: 0; transform: translateY(20px); }
  100% { opacity: 1; transform: translateY(0); }
}

.break-keep {
  word-break: keep-all;
}
</style>