<template>
  <!-- 💡 수정 1: 전체 세로 여백을 모바일에서 살짝 줄임 (space-y-4) -->
  <div class="max-w-5xl mx-auto space-y-4 md:space-y-6">
    <div>
      <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors tracking-tight">출퇴근 관리</h1>
      <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">오늘의 근태 상태를 기록하고 관리하세요.</p>
    </div>

    <!-- 💡 수정 2: Grid 간격을 모바일에 맞게 축소 (gap-4) -->
    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6">
      
      <!-- 메인 출퇴근 패널 (좌측/상단) -->
      <div
        class="md:col-span-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl md:rounded-3xl p-5 md:p-8 shadow-sm flex flex-col items-center justify-center space-y-5 md:space-y-6 transition-colors">
        
        <div class="text-center">
          <p class="text-base md:text-lg font-medium text-zinc-500 dark:text-zinc-400">{{ currentDate }}</p>
          <!-- 💡 수정 3: 시계 폰트 크기를 모바일 4xl, PC 5xl로 반응형 적용 -->
          <p class="text-4xl md:text-5xl font-bold text-zinc-800 dark:text-zinc-100 tracking-tight mt-1 md:mt-2">{{ currentTime }}</p>
        </div>

        <!-- 네트워크 연결 상태 배지 -->
        <div class="flex items-center space-x-1.5 md:space-x-2 text-xs md:text-sm px-2.5 py-1 md:px-3 md:py-1.5 rounded-full transition-all duration-300"
          :class="isConnected
            ? 'text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-900/30 border border-transparent dark:border-emerald-800/50'
            : 'text-red-600 dark:text-red-400 bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800/50'">
          <Wifi v-if="isConnected" class="size-3 md:size-4" />
          <WifiOff v-else class="size-3 md:size-4" />
          <span class="font-medium">
            {{ isCheckingNetwork ? '연결 확인 중...' : isConnected ? '서버 연결됨' : '서버 연결 끊김' }}
          </span>
          <span v-if="isConnected" class="size-1.5 rounded-full bg-emerald-500 animate-pulse"></span>
        </div>

        <!-- 💡 수정 5: 버튼 사이 간격과 상하 패딩(py) 조절 -->
        <div class="flex gap-3 md:gap-4 w-full max-w-md mt-2 md:mt-4">
          <button @click="clockIn" :disabled="status !== 'BEFORE_WORK' || isLoading || !isConnected"
            class="flex-1 py-3 md:py-4 rounded-xl font-bold text-base md:text-lg transition-all flex items-center justify-center gap-2"
            :class="status === 'BEFORE_WORK' && !isLoading ? 'bg-blue-600 text-white hover:bg-blue-700 shadow-md' : 'bg-zinc-100 dark:bg-zinc-700/50 text-zinc-400 dark:text-zinc-500 cursor-not-allowed'">
            <Loader2 v-if="isLoading && status === 'BEFORE_WORK'" class="size-4 md:size-5 animate-spin" />
            {{ isLoading && status === 'BEFORE_WORK' ? '분석 중...' : '출근하기' }}
          </button>

          <button @click="clockOut" :disabled="status !== 'WORKING' || isLoading || !isConnected"
            class="flex-1 py-3 md:py-4 rounded-xl font-bold text-base md:text-lg transition-all flex items-center justify-center gap-2"
            :class="status === 'WORKING' && !isLoading ? 'bg-zinc-800 dark:bg-zinc-100 text-white dark:text-zinc-900 hover:bg-zinc-900 dark:hover:bg-white shadow-md' : 'bg-zinc-100 dark:bg-zinc-700/50 text-zinc-400 dark:text-zinc-500 cursor-not-allowed'">
            <Loader2 v-if="isLoading && status === 'WORKING'" class="size-4 md:size-5 animate-spin" />
            {{ isLoading && status === 'WORKING' ? '분석 중...' : '퇴근하기' }}
          </button>
        </div>

        <!-- 로딩 스켈레톤 -->
        <div v-if="isLoading" class="w-full max-w-md mt-4 md:mt-6 animate-pulse">
          <div class="bg-zinc-50 dark:bg-zinc-800/50 border border-zinc-100 dark:border-zinc-700/50 rounded-xl md:rounded-2xl p-4 md:p-5 flex items-center gap-3 md:gap-4 transition-colors">
            <div class="bg-zinc-200 dark:bg-zinc-700 p-2 md:p-2.5 rounded-lg md:rounded-xl shrink-0">
              <Sparkles class="size-4 md:size-5 text-zinc-300 dark:text-zinc-500" />
            </div>
            <div class="flex-1 space-y-2">
              <div class="h-2 md:h-3 bg-zinc-200 dark:bg-zinc-700 rounded w-1/4"></div>
              <div class="h-2 md:h-3 bg-zinc-200 dark:bg-zinc-700 rounded w-full"></div>
            </div>
          </div>
        </div>

        <!-- AI 출근 분석 메시지 -->
        <!-- 💡 수정 6: AI 메시지 박스 여백 및 글자 크기 최적화 -->
        <div v-if="checkInAiMessage && !isLoading" class="w-full max-w-md mt-4 md:mt-6 text-left animate-fade-in-up">
          <div class="bg-indigo-50/80 dark:bg-indigo-900/20 border border-indigo-100 dark:border-indigo-800/50 rounded-xl md:rounded-2xl p-4 md:p-5 shadow-sm relative overflow-hidden transition-colors">
            <div class="absolute -right-4 -top-4 w-12 h-12 md:w-16 md:h-16 bg-indigo-200/50 dark:bg-indigo-900/40 rounded-full blur-xl"></div>
            <div class="relative z-10 flex items-start gap-3 md:gap-4">
              <div class="bg-indigo-100 dark:bg-indigo-900/50 text-indigo-600 dark:text-indigo-400 p-2 md:p-2.5 rounded-lg md:rounded-xl shrink-0 shadow-sm transition-colors">
                <Sparkles class="size-4 md:size-5" />
              </div>
              <div>
                <h4 class="text-xs md:text-sm font-bold text-indigo-900 dark:text-indigo-300 mb-1 tracking-tight">AI 출근 패턴 분석</h4>
                <p class="text-[0.85rem] md:text-[0.95rem] text-indigo-800 dark:text-indigo-200/80 leading-relaxed break-keep">{{ checkInAiMessage }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- AI 퇴근 분석 메시지 -->
        <div v-if="checkOutAiMessage && !isLoading" class="w-full max-w-md mt-3 md:mt-4 text-left animate-fade-in-up" style="animation-delay: 100ms;">
          <div class="bg-emerald-50/80 dark:bg-emerald-900/20 border border-emerald-100 dark:border-emerald-800/50 rounded-xl md:rounded-2xl p-4 md:p-5 shadow-sm relative overflow-hidden transition-colors">
            <div class="absolute -right-4 -top-4 w-12 h-12 md:w-16 md:h-16 bg-emerald-200/50 dark:bg-emerald-900/40 rounded-full blur-xl"></div>
            <div class="relative z-10 flex items-start gap-3 md:gap-4">
              <div class="bg-emerald-100 dark:bg-emerald-900/50 text-emerald-600 dark:text-emerald-400 p-2 md:p-2.5 rounded-lg md:rounded-xl shrink-0 shadow-sm transition-colors">
                <Sparkles class="size-4 md:size-5" />
              </div>
              <div>
                <h4 class="text-xs md:text-sm font-bold text-emerald-900 dark:text-emerald-300 mb-1 tracking-tight">AI 퇴근 패턴 분석</h4>
                <p class="text-[0.85rem] md:text-[0.95rem] text-emerald-800 dark:text-emerald-200/80 leading-relaxed break-keep">{{ checkOutAiMessage }}</p>
              </div>
            </div>
          </div>
        </div>

        <!-- 오늘 근무 시간 -->
        <div v-if="status === 'WORKING'" class="text-center animate-fade-in mt-4 md:mt-6">
          <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mb-1 transition-colors">오늘 근무한 시간</p>
          <p class="text-2xl md:text-3xl font-semibold text-blue-600 dark:text-blue-400 font-mono transition-colors">{{ workDuration }}</p>
        </div>
      </div>

      <!-- 오늘의 기록 패널 (우측/하단) -->
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl md:rounded-3xl p-5 md:p-6 shadow-sm flex flex-col space-y-4 transition-colors">
        <h3 class="font-semibold text-zinc-800 dark:text-zinc-100 flex items-center gap-2 transition-colors">
          <User class="size-4 md:size-5" />오늘의 기록
        </h3>

        <div class="space-y-4 flex-1 mt-2">
          <!-- 💡 수정 7: 리스트 내부의 폰트 크기 조절 -->
          <div class="flex justify-between items-center border-b border-zinc-100 dark:border-zinc-700 pb-3 transition-colors">
            <span class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400">출근 시간</span>
            <span class="text-sm md:text-base font-medium text-zinc-800 dark:text-zinc-100" v-if="checkInTime">{{ checkInTime }}</span>
            <span class="text-xs md:text-sm text-zinc-300 dark:text-zinc-600" v-else>--:--</span>
          </div>
          
          <div class="flex justify-between items-center border-b border-zinc-100 dark:border-zinc-700 pb-3 transition-colors">
            <span class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400">퇴근 시간</span>
            <span class="text-sm md:text-base font-medium text-zinc-800 dark:text-zinc-100" v-if="checkOutTime">{{ checkOutTime }}</span>
            <span class="text-xs md:text-sm text-zinc-300 dark:text-zinc-600" v-else>--:--</span>
          </div>
          
          <div class="flex justify-between items-center pb-3">
            <span class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400">현재 상태</span>
            <span class="px-2 md:px-2.5 py-1 text-[10px] md:text-xs font-semibold rounded-full transition-colors"
              :class="{
                'bg-zinc-100 text-zinc-500 dark:bg-zinc-700 dark:text-zinc-300': status === 'BEFORE_WORK',
                'bg-blue-100 text-blue-700 dark:bg-blue-900/40 dark:text-blue-400': status === 'WORKING',
                'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/40 dark:text-emerald-400': status === 'DONE'
              }">{{ statusText }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- 토스트 알림 -->
  <Transition name="toast">
    <div v-if="toast.show"
      class="fixed bottom-[max(24px,env(safe-area-inset-bottom))] right-6 z-50 px-4 py-3 rounded-xl shadow-lg text-sm font-bold text-white flex items-center gap-2"
      :class="toast.type === 'success' ? 'bg-emerald-600' : 'bg-red-600'">
      <AlertTriangle class="size-4" />
      {{ toast.message }}
    </div>
  </Transition>

  <!-- 퇴근 기록 모달창 -->
  <Teleport to="body">
    <div v-if="showCheckoutModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm animate-fade-in-up transition-colors duration-300">
      
      <!-- 💡 수정 8: 모바일에서 모달이 화면을 너무 꽉 채우지 않도록 여백(p-6) 조절 -->
      <div class="bg-white dark:bg-zinc-800 p-6 md:p-8 rounded-2xl md:rounded-3xl shadow-2xl max-w-md w-full mx-auto transform transition-all scale-100 border border-transparent dark:border-zinc-700">
        
        <div class="size-12 md:size-16 bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 rounded-full flex items-center justify-center mx-auto mb-4 md:mb-5 shadow-inner transition-colors">
          <Briefcase class="size-6 md:size-8" />
        </div>

        <h3 class="text-xl md:text-2xl font-bold text-center text-zinc-800 dark:text-zinc-100 mb-2 transition-colors">오늘 하루도 고생하셨습니다!</h3>
        <p class="text-sm md:text-[0.95rem] text-center text-zinc-500 dark:text-zinc-400 mb-5 md:mb-6 leading-relaxed transition-colors">
          퇴근하기 전, 오늘 가장 집중했던 업무나<br />핵심 성과를 한 줄로 남겨주세요. (선택)
        </p>

        <div class="mb-6 md:mb-8">
          <div class="relative">
            <Edit3 class="absolute left-3.5 md:left-4 top-3.5 md:top-4 size-4 md:size-5 text-zinc-400 dark:text-zinc-500 transition-colors" />
            <textarea v-model="checkoutMemo" rows="3" placeholder="예: 결제 모듈 QA 테스트 시나리오 작성 완료"
              class="w-full pl-10 md:pl-12 pr-3 md:pr-4 py-3 md:py-4 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 placeholder:text-zinc-400 dark:placeholder:text-zinc-600 rounded-xl text-[16px] md:text-sm focus:bg-white dark:focus:bg-zinc-900 focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100 dark:focus:ring-emerald-900/50 outline-none transition-all resize-none custom-scrollbar"></textarea>
          </div>
        </div>

        <div class="flex gap-2 md:gap-3">
          <button @click="showCheckoutModal = false"
            class="flex-1 py-3 md:py-3.5 bg-zinc-100 dark:bg-zinc-700 hover:bg-zinc-200 dark:hover:bg-zinc-600 text-zinc-600 dark:text-zinc-300 rounded-xl text-sm md:text-base font-bold transition-colors">
            취소
          </button>
          <button @click="confirmClockOut" :disabled="isLoading"
            class="flex-[2] py-3 md:py-3.5 bg-emerald-600 dark:bg-emerald-500 hover:bg-emerald-700 dark:hover:bg-emerald-600 text-white rounded-xl text-sm md:text-base font-bold transition-all shadow-md flex justify-center items-center gap-2 disabled:opacity-70">
            <Loader2 v-if="isLoading" class="size-4 animate-spin" />
            <span v-else>퇴근 기록 완료하기</span>
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue";
import {
  Wifi,
  WifiOff,
  User,
  Sparkles,
  Loader2,
  Briefcase,
  Edit3,
  AlertTriangle
} from "lucide-vue-next";
import { useAuthStore } from "@/stores/auth";
import http from '@/api/axios';

const authStore = useAuthStore();

const toast = ref({ show: false, message: '', type: 'error' });
const showToast = (message, type = 'error') => {
  toast.value = { show: true, message, type };
  setTimeout(() => { toast.value.show = false; }, 3500);
};

const currentTime = ref("");
const currentDate = ref("");
let timerInterval = null;

const status = ref("BEFORE_WORK");
const checkInTime = ref(null);
const checkOutTime = ref(null);
const workSeconds = ref(0);
let workTimerInterval = null;

const checkInAiMessage = ref("");
const checkOutAiMessage = ref("");
const isLoading = ref(false);
let aiPollInterval = null;

const pollAiMessage = (type) => {
  if (aiPollInterval) clearInterval(aiPollInterval);
  let tries = 0;
  aiPollInterval = setInterval(async () => {
    tries++;
    try {
      const res = await http.get(`/api/attendance/today/${userId.value}`);
      const record = res.data.record;
      if (type === 'in' && record?.check_in_message) {
        checkInAiMessage.value = record.check_in_message;
        clearInterval(aiPollInterval);
      } else if (type === 'out' && record?.check_out_message) {
        checkOutAiMessage.value = record.check_out_message;
        clearInterval(aiPollInterval);
      }
    } catch { /* ignore */ }
    if (tries >= 15) clearInterval(aiPollInterval); // 최대 45초
  }, 3000);
};

const showCheckoutModal = ref(false);
const checkoutMemo = ref("");

// 네트워크 연결 상태
const isConnected = ref(true);
const isCheckingNetwork = ref(false);
let networkInterval = null;

const checkNetworkStatus = async () => {
  if (!navigator.onLine) {
    isConnected.value = false;
    return;
  }
  isCheckingNetwork.value = true;
  try {
    await http.get('/api/health', { timeout: 5000 });
    isConnected.value = true;
  } catch {
    isConnected.value = false;
  } finally {
    isCheckingNetwork.value = false;
  }
};

// 데이터베이스용 사용자 ID (에러 방어 로직 추가)
const userId = computed(() => authStore.userId || localStorage.getItem("user_id"));
const attendanceId = ref(null);

const statusText = computed(() => {
  const map = {
    BEFORE_WORK: "출근 전",
    WORKING: "업무 중",
    DONE: "퇴근 완료"
  };
  return map[status.value];
});

const workDuration = computed(() => {
  const h = Math.floor(workSeconds.value / 3600)
    .toString()
    .padStart(2, "0");
  const m = Math.floor((workSeconds.value % 3600) / 60)
    .toString()
    .padStart(2, "0");
  const s = (workSeconds.value % 60).toString().padStart(2, "0");
  return `${h}:${m}:${s}`;
});

const updateTime = () => {
  const now = new Date();
  currentDate.value = now.toLocaleDateString("ko-KR", {
    year: "numeric",
    month: "long",
    day: "numeric",
    weekday: "long"
  });
  currentTime.value = now.toLocaleTimeString("en-US", {
    hour12: false,
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit"
  });
};

const fetchTodayStatus = async () => {
  if (!userId.value) return;
  try {
    const res = await http.get(`/api/attendance/today/${userId.value}`);
    const data = res.data; // Axios는 데이터가 이미 파싱되어 있습니다.

    if (data.record) {
      status.value = data.status;
      attendanceId.value = data.record.id;

      const ciDate = new Date(data.record.check_in_time);
      checkInTime.value = ciDate.toLocaleTimeString("en-US", { hour12: false, hour: "2-digit", minute: "2-digit" });

      if (data.record.check_in_message) checkInAiMessage.value = data.record.check_in_message;

      if (data.status === "WORKING") {
        workSeconds.value = Math.floor((new Date() - ciDate) / 1000);
        startWorkTimer(ciDate);
      } else if (data.status === "DONE") {
        const coDate = new Date(data.record.check_out_time);
        checkOutTime.value = coDate.toLocaleTimeString("en-US", { hour12: false, hour: "2-digit", minute: "2-digit" });
        workSeconds.value = data.record.work_seconds;
        if (data.record.check_out_message) checkOutAiMessage.value = data.record.check_out_message;
      }
    }
  } catch (error) {
    console.error("출석 정보 불러오기 실패:", error);
  }
};

const getGpsCoords = () => new Promise((resolve, reject) => {
  if (!navigator.geolocation) return reject(new Error('GPS_NOT_SUPPORTED'));
  navigator.geolocation.getCurrentPosition(
    (pos) => resolve({ latitude: pos.coords.latitude, longitude: pos.coords.longitude }),
    (err) => reject(err),
    { timeout: 10000, maximumAge: 0, enableHighAccuracy: true }
  );
});

const clockIn = async () => {
  try {
    isLoading.value = true;
    let coords = {};
    try {
      coords = await getGpsCoords();
    } catch {
      showToast('위치 정보를 가져올 수 없습니다. 브라우저의 위치 접근 권한을 허용해주세요.');
      return;
    }
    const res = await http.post(`/api/attendance/check-in`, { user_id: userId.value, ...coords });
    const data = res.data;

    const ciDate = new Date(data.record.check_in_time);
    checkInTime.value = ciDate.toLocaleTimeString("en-US", { hour12: false, hour: "2-digit", minute: "2-digit" });
    status.value = "WORKING";
    attendanceId.value = data.record.id;
    workSeconds.value = 0;

    if (data.record.check_in_message) {
      checkInAiMessage.value = data.record.check_in_message;
    } else {
      pollAiMessage('in');
    }

    startWorkTimer(ciDate);
  } catch (error) {
    const errorMsg = error.response?.data?.detail || "출근 처리 중 오류가 발생했습니다.";
    showToast(errorMsg);
  } finally {
    isLoading.value = false;
  }
};

const clockOut = () => {
  checkoutMemo.value = ""; // 창 열 때 메모 초기화
  showCheckoutModal.value = true;
};

const confirmClockOut = async () => {
  if (!attendanceId.value) return;

  isLoading.value = true;
  try {
    let coords = {};
    try {
      coords = await getGpsCoords();
    } catch {
      showToast('위치 정보를 가져올 수 없습니다. 브라우저의 위치 접근 권한을 허용해주세요.');
      return;
    }
    const res = await http.put(`/api/attendance/check-out`, {
      attendance_id: attendanceId.value,
      daily_memo: checkoutMemo.value,
      ...coords
    });

    const data = res.data;
    showCheckoutModal.value = false;

    await fetchTodayStatus();
    if (!checkOutAiMessage.value) pollAiMessage('out');

  } catch (error) {
    const errorMsg = error.response?.data?.detail || "퇴근 처리 중 문제가 발생했습니다.";
    showToast(errorMsg);
  } finally {
    isLoading.value = false;
  }
};


// 중복되는 타이머 로직을 함수로 뺐습니다.
const startWorkTimer = (startTime) => {
  if (workTimerInterval) clearInterval(workTimerInterval);
  workTimerInterval = setInterval(() => {
    workSeconds.value = Math.floor((new Date() - startTime) / 1000);
  }, 1000);
};

onMounted(() => {
  fetchTodayStatus();
  updateTime();
  timerInterval = setInterval(updateTime, 1000);
  checkNetworkStatus();
  networkInterval = setInterval(checkNetworkStatus, 30000);
  window.addEventListener('online', checkNetworkStatus);
  window.addEventListener('offline', () => { isConnected.value = false; });
});

onUnmounted(() => {
  if (timerInterval) clearInterval(timerInterval);
  if (workTimerInterval) clearInterval(workTimerInterval);
  if (networkInterval) clearInterval(networkInterval);
  if (aiPollInterval) clearInterval(aiPollInterval);
  window.removeEventListener('online', checkNetworkStatus);
  window.removeEventListener('offline', () => { isConnected.value = false; });
});
</script>

<style scoped>
.animate-fade-in {
  animation: fadeIn 0.5s ease-in-out;
}
@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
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
.break-keep {
  word-break: keep-all;
}
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(10px); }
</style>