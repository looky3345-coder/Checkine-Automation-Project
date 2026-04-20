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
import { Wifi, User, Sparkles, Loader2 } from 'lucide-vue-next';
import { useAuthStore } from '@/stores/auth'; 

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const authStore = useAuthStore(); 

const currentTime = ref('');
const currentDate = ref('');
let timerInterval = null;

const status = ref('BEFORE_WORK');
const checkInTime = ref(null);
const checkOutTime = ref(null);
const workSeconds = ref(0);
let workTimerInterval = null;

const checkInAiMessage = ref('');
const checkOutAiMessage = ref('');
const isLoading = ref(false);

// 데이터베이스용 사용자 ID (에러 방어 로직 추가)
const userId = ref(localStorage.getItem('user_id'));
const attendanceId = ref(null); 

const statusText = computed(() => {
  const map = {
    'BEFORE_WORK': '출근 전',
    'WORKING': '업무 중',
    'DONE': '퇴근 완료'
  };
  return map[status.value];
});

const workDuration = computed(() => {
  const h = Math.floor(workSeconds.value / 3600).toString().padStart(2, '0');
  const m = Math.floor((workSeconds.value % 3600) / 60).toString().padStart(2, '0');
  const s = (workSeconds.value % 60).toString().padStart(2, '0');
  return `${h}:${m}:${s}`;
});

const updateTime = () => {
  const now = new Date();
  currentDate.value = now.toLocaleDateString('ko-KR', { year: 'numeric', month: 'long', day: 'numeric', weekday: 'long' });
  currentTime.value = now.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit', second: '2-digit' });
};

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
      
      if (data.record.check_in_message) checkInAiMessage.value = data.record.check_in_message;
      
      if (data.status === 'WORKING') {
        workSeconds.value = Math.floor((new Date() - ciDate) / 1000);
        workTimerInterval = setInterval(() => { workSeconds.value++; }, 1000);
      } else if (data.status === 'DONE') {
        const coDate = new Date(data.record.check_out_time);
        checkOutTime.value = coDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
        workSeconds.value = data.record.work_seconds;
        if (data.record.check_out_message) checkOutAiMessage.value = data.record.check_out_message;
      }
    }
  } catch (error) {
    console.error("출석 정보 불러오기 실패:", error);
  }
};

const clockIn = async () => {
  try {
    isLoading.value = true;
    const res = await fetch(`${API_BASE_URL}/api/attendance/check-in`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: userId.value }) 
    });
    if (!res.ok) throw new Error(await res.text());
    
    const data = await res.json();
    const ciDate = new Date(data.record.check_in_time);
    
    checkInTime.value = ciDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
    status.value = 'WORKING';
    attendanceId.value = data.record.id; 
    workSeconds.value = 0;
    
    // 💡 AI 메시지가 있을 때만 슬랙 전송
    if (data.record.check_in_message) {
      checkInAiMessage.value = data.record.check_in_message;
      await sendSlackNotification('IN', data.record.check_in_message);
    }
    
    workTimerInterval = setInterval(() => { workSeconds.value++; }, 1000);
    
  } catch (error) {
    alert("출근 처리 중 오류가 발생했습니다.");
    console.error(error);
  } finally {
    isLoading.value = false;
  }
};

const clockOut = async () => {
  if (!attendanceId.value) return alert("출근 기록을 찾을 수 없습니다.");
  try {
    isLoading.value = true;
    const res = await fetch(`${API_BASE_URL}/api/attendance/check-out`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ attendance_id: attendanceId.value }) 
    });
    if (!res.ok) throw new Error(await res.text());
    
    const data = await res.json();
    const coDate = new Date(data.record.check_out_time);
    
    checkOutTime.value = coDate.toLocaleTimeString('en-US', { hour12: false, hour: '2-digit', minute: '2-digit' });
    status.value = 'DONE';
    workSeconds.value = data.record.work_seconds; 
    
    // 💡 로직 정리: 퇴근 메시지가 있으면 담아서 한 번만 호출
    const msg = data.record.check_out_message || "오늘 업무도 고생 많으셨습니다!";
    checkOutAiMessage.value = data.record.check_out_message;
    
    await sendSlackNotification('OUT', msg);

    if (workTimerInterval) clearInterval(workTimerInterval);
    alert("성공적으로 퇴근 처리되었습니다. 고생하셨습니다!");
  } catch (error) {
    alert("퇴근 처리 중 오류가 발생했습니다.");
  } finally {
    isLoading.value = false;
  }
};

const sendSlackNotification = async (type, ai_message) => {
  try {
    await fetch(`${API_BASE_URL}/api/notifications/slack`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        userName: authStore.userName,
        status: type === 'IN' ? '출근' : '퇴근',
        // 💡 중요: 백엔드 SlackRequest 모델에서 정의한 이름과 똑같아야 합니다!
        // 아까 ai_message로 고치셨다면 아래를 ai_message로 적어주세요.
        ai_message: ai_message 
      })
    });
  } catch (error) {
    console.error("슬랙 알림 전송 실패:", error);
  }
};
onMounted(() => {
  fetchTodayStatus(); 
  updateTime();
  timerInterval = setInterval(updateTime, 1000);
});

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval);
  if (workTimerInterval) clearInterval(workTimerInterval);
});
</script>

<style scoped>
.animate-fade-in { animation: fadeIn 0.5s ease-in-out; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.animate-fade-in-up { animation: fadeInUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards; }
@keyframes fadeInUp { 0% { opacity: 0; transform: translateY(20px); } 100% { opacity: 1; transform: translateY(0); } }
.break-keep { word-break: keep-all; }
</style>