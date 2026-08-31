<template>
  <!-- 💡 수정 1: 모바일에서는 각 섹션 사이의 간격을 살짝 줄임 (space-y-6) -->
  <div class="max-w-5xl mx-auto space-y-6 md:space-y-8 animate-fade-in-up">
    <div>
      <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors tracking-tight">근태 통계</h1>
      <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">나의 근무 패턴과 성실도를 데이터로 확인하세요.</p>
    </div>

    <!-- 상단 4개 요약 카드 (이 부분은 기존 grid가 이미 모바일에 잘 맞춰져 있어 여백과 글씨 크기만 조절합니다) -->
    <div v-if="stats" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
      <div v-for="item in summaryItems" :key="item.label"
        class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-4 md:p-6 rounded-2xl shadow-sm hover:border-zinc-300 dark:hover:border-zinc-500 transition-colors">
        <div class="flex items-center justify-between mb-2 md:mb-3">
          <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider">{{ item.label }}</p>
          <component :is="item.icon" :class="['size-4 transition-colors', item.color]" />
        </div>
        <p class="text-xl md:text-2xl font-black text-zinc-900 dark:text-zinc-100 transition-colors">{{ item.value }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6">
      
      <!-- 좌측: 차트 영역 -->
      <!-- 💡 수정 2: 모바일 패딩 축소 (p-5) 및 제목 크기 조절 -->
      <div class="md:col-span-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl md:rounded-3xl p-5 md:p-8 shadow-sm transition-colors">
        <div class="flex justify-between items-start mb-6 md:mb-8">
          <div>
            <h3 class="text-base md:text-lg font-bold text-zinc-800 dark:text-zinc-100 transition-colors">최근 근무 시간 트렌드</h3>
            <!-- 💡 모바일에서는 '터치', PC에서는 '마우스를 올리면'으로 문구 분리도 가능하지만 우선 크기만 조절합니다 -->
            <p class="text-[10px] md:text-xs text-zinc-400 dark:text-zinc-500 mt-1 transition-colors">상세 시간을 확인하려면 막대그래프를 탭(클릭)하세요.</p>
          </div>
        </div>

        <div class="flex items-end justify-around h-48 md:h-56 border-b border-zinc-100 dark:border-zinc-700/50 pb-2 mt-4 relative transition-colors">
          <!-- 💡 수정 3: 모바일에서 막대그래프가 너무 뚱뚱해서 잘리지 않도록 너비 축소 (w-8) -->
          <div v-for="item in stats?.chart_data" :key="item.date"
            class="w-8 sm:w-12 md:w-16 flex flex-col items-center justify-end h-full gap-2 group cursor-pointer">
            
            <div class="absolute bottom-full mb-2 opacity-0 group-hover:opacity-100 transition-all pointer-events-none">
              <div class="bg-zinc-800 dark:bg-zinc-100 text-white dark:text-zinc-900 text-[9px] md:text-[10px] px-2 py-1 rounded shadow-xl font-bold transition-colors whitespace-nowrap">
                {{ item.hours }}시간
              </div>
            </div>

            <div class="w-full bg-violet-400 dark:bg-violet-500/80 rounded-t-md md:rounded-t-lg transition-all duration-500 group-hover:bg-indigo-600 dark:group-hover:bg-indigo-400 group-hover:scale-x-110"
              :style="{ height: `${Math.max((item.hours / 15) * 100, 4)}%` }"></div>
            <span class="text-[9px] md:text-[10px] font-bold text-zinc-400 dark:text-zinc-500 group-hover:text-zinc-800 dark:group-hover:text-zinc-200 transition-colors">{{ item.date }}</span>
          </div>
        </div>
      </div>

      <!-- 우측: AI 종합 리포트 영역 -->
      <!-- 💡 수정 4: 모바일에서는 높이를 조금 더 유연하게 (min-h-[300px]) -->
      <div id="pdf-report-area"
        class="bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-100 dark:border-indigo-800/50 rounded-2xl md:rounded-3xl p-5 md:p-8 shadow-sm relative overflow-hidden flex flex-col h-full min-h-[300px] md:min-h-[400px] transition-colors">
        
        <Sparkles class="absolute -top-2 -right-2 size-16 md:size-20 text-indigo-200 dark:text-indigo-800/30 opacity-30 rotate-12 transition-colors" />

        <div class="flex flex-col flex-1 bg-indigo-50 dark:bg-transparent p-1 md:p-2 rounded-xl transition-colors">
          <h3 class="text-base md:text-lg font-bold text-indigo-900 dark:text-indigo-300 mb-4 md:mb-6 flex items-center gap-2 z-10 transition-colors">
            <div class="bg-indigo-600 dark:bg-indigo-500/50 p-1 md:p-1.5 rounded-lg transition-colors">
              <Sparkles class="size-3 md:size-4 text-white dark:text-indigo-200" />
            </div>
            AI 종합 리포트
          </h3>

          <div v-if="stats && !stats.has_data" class="flex-1 flex flex-col items-center justify-center space-y-2 z-10 text-center px-4">
            <Sparkles class="size-8 md:size-10 text-indigo-300 dark:text-indigo-700" />
            <p class="text-xs md:text-sm font-bold text-indigo-400 dark:text-indigo-500 transition-colors">이번 달 근태 기록이 없습니다.</p>
            <p class="text-[10px] md:text-xs text-indigo-300 dark:text-indigo-600">출퇴근 기록이 쌓이면 AI 리포트가 생성됩니다.</p>
          </div>

          <div v-else-if="!stats?.ai_report" class="flex-1 flex flex-col items-center justify-center space-y-4 z-10">
            <div class="size-8 md:size-10 border-4 border-indigo-100 dark:border-indigo-800/50 border-t-indigo-600 dark:border-t-indigo-400 rounded-full animate-spin transition-colors"></div>
            <p class="text-xs md:text-sm font-bold text-indigo-400 dark:text-indigo-500 transition-colors">분석 중...</p>
          </div>

          <div v-else class="flex-1 custom-scrollbar z-10 pr-1 md:pr-2">
            <!-- 💡 수정 5: 리포트 본문 글자 크기를 모바일에 맞게 약간 축소 -->
            <div class="text-[0.8rem] md:text-[0.9rem] text-indigo-800/90 dark:text-indigo-200/90 leading-[1.7] md:leading-[1.8] break-keep prose prose-sm md:prose-indigo dark:prose-invert max-w-none transition-colors"
              v-html="formattedAiReport"></div>
          </div>
        </div>

        <button @click="openPreview" :disabled="!stats?.ai_report || isGenerating"
          class="no-print mt-4 md:mt-6 w-full py-3 md:py-4 bg-white dark:bg-zinc-800 hover:bg-indigo-600 dark:hover:bg-indigo-500 hover:text-white text-indigo-700 dark:text-indigo-400 border border-indigo-200 dark:border-indigo-800/50 rounded-xl md:rounded-2xl text-xs md:text-sm font-bold transition-all z-10 shadow-sm flex justify-center items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed">
          <span v-if="isGenerating" class="size-3 md:size-4 border-2 border-indigo-200 dark:border-indigo-700 border-t-indigo-600 dark:border-t-indigo-400 rounded-full animate-spin transition-colors"></span>
          <Download v-else class="size-3 md:size-4" />
          {{ isGenerating ? "PDF 생성 중..." : "상세 분석 PDF 미리보기" }}
        </button>
      </div>
    </div>

    <!-- 하단: 주간 스크럼 영역 -->
    <!-- 💡 수정 6: 모바일에서 버튼과 타이틀이 겹치지 않도록 flex 방향 조절 -->
    <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl md:rounded-3xl p-5 md:p-8 shadow-sm transition-colors mt-4 md:mt-6">
      
      <!-- 모바일: flex-col(위아래 배치), PC: sm:flex-row(좌우 배치) -->
      <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-5 md:mb-6">
        <div>
          <h3 class="text-base md:text-lg font-bold text-zinc-800 dark:text-zinc-100 transition-colors flex items-center gap-2">
            <span class="bg-blue-100 dark:bg-blue-900/50 p-1 md:p-1.5 rounded-lg">
              <FileText class="size-3 md:size-4 text-blue-600 dark:text-blue-400" />
            </span>
            이번 주 주간 스크럼
          </h3>
          <p class="text-[10px] md:text-xs text-zinc-400 dark:text-zinc-500 mt-1 md:mt-2 transition-colors">매일 퇴근할 때 남긴 메모를 바탕으로 주간 보고서를 자동 생성합니다.</p>
        </div>

        <!-- 💡 버튼도 모바일에서는 가로 꽉 차게 (w-full sm:w-auto) -->
        <button @click="fetchWeeklyScrum" :disabled="isGeneratingScrum"
          class="w-full sm:w-auto justify-center px-5 py-2.5 bg-zinc-900 dark:bg-zinc-100 hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl text-xs md:text-sm font-bold transition-all flex items-center gap-2 shadow-sm disabled:opacity-70">
          <Loader2 v-if="isGeneratingScrum" class="size-3 md:size-4 animate-spin" />
          <Sparkles v-else class="size-3 md:size-4" />
          {{ isGeneratingScrum ? "AI가 스크럼 작성 중..." : "주간 스크럼 생성하기" }}
        </button>
      </div>

      <div class="bg-zinc-50 dark:bg-zinc-900/50 rounded-xl md:rounded-2xl p-4 md:p-6 min-h-[150px] md:min-h-[200px] border border-zinc-100 dark:border-zinc-700/50 transition-colors">
        <div v-if="!weeklyScrumContent"
          class="h-full flex flex-col items-center justify-center text-zinc-400 dark:text-zinc-500 space-y-2 md:space-y-3 opacity-70 py-8 md:py-10">
          <Bot class="size-8 md:size-10" />
          <p class="text-xs md:text-sm font-medium">버튼을 눌러 이번 주 업무를 요약해 보세요!</p>
        </div>

        <div v-else
          class="text-[0.85rem] md:text-[0.9rem] leading-[1.7] md:leading-[1.8] break-keep prose prose-sm md:prose-zinc dark:prose-invert max-w-none transition-colors"
          v-html="formattedWeeklyScrum"></div>
      </div>
    </div>
  </div>

  <!-- PDF 미리보기 모달창 -->
  <div v-if="isPreviewOpen"
    class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/50 dark:bg-zinc-900/80 backdrop-blur-sm transition-colors">
    <!-- 💡 수정 7: z-index 조정(헤더/사이드바 대응) 및 화면 높이를 100dvh에 가깝게 조절 -->
    <div class="bg-white dark:bg-zinc-800 rounded-2xl md:rounded-3xl w-full max-w-4xl h-[90dvh] md:h-[85vh] flex flex-col overflow-hidden shadow-2xl animate-fade-in-up transition-colors">
      
      <div class="flex justify-between items-center px-4 md:px-6 py-3 md:py-4 border-b border-zinc-100 dark:border-zinc-700 transition-colors">
        <h2 class="text-base md:text-lg font-bold text-zinc-800 dark:text-zinc-100 flex items-center gap-2 transition-colors">
          <span class="bg-indigo-100 dark:bg-indigo-900/50 p-1 md:p-1.5 rounded-lg transition-colors">
            <Download class="size-3 md:size-4 text-indigo-600 dark:text-indigo-400" />
          </span>
          리포트 미리보기
        </h2>
        <button @click="isPreviewOpen = false"
          class="text-zinc-400 dark:text-zinc-500 hover:text-zinc-800 dark:hover:text-zinc-300 text-xs md:text-sm font-bold px-2 md:px-3 py-1 bg-zinc-100 dark:bg-zinc-700/50 rounded-lg transition-colors">
          닫기
        </button>
      </div>

      <div class="flex-1 bg-zinc-200 dark:bg-zinc-900 p-2 sm:p-4 relative transition-colors">
        <div v-if="!pdfUrl" class="absolute inset-0 flex items-center justify-center">
          <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 font-bold transition-colors">문서를 불러오는 중입니다...</p>
        </div>
        <iframe v-else :src="pdfUrl" class="w-full h-full border-0 rounded-lg md:rounded-xl shadow-inner bg-white"></iframe>
      </div>

      <!-- 💡 수정 8: 모바일에서는 버튼을 꽉 차게 위아래로 배치, PC에서는 우측 정렬 -->
      <div class="p-3 md:p-4 border-t border-zinc-100 dark:border-zinc-700 flex flex-col sm:flex-row justify-end gap-2 md:gap-3 bg-white dark:bg-zinc-800 transition-colors">
        <button @click="isPreviewOpen = false"
          class="w-full sm:w-auto justify-center px-4 md:px-5 py-2.5 text-xs md:text-sm font-bold text-zinc-600 dark:text-zinc-300 bg-zinc-100 dark:bg-zinc-700 hover:bg-zinc-200 dark:hover:bg-zinc-600 rounded-xl transition-colors">
          취소
        </button>
        <button @click="downloadPDF"
          class="w-full sm:w-auto justify-center px-4 md:px-5 py-2.5 text-xs md:text-sm font-bold text-white bg-indigo-600 dark:bg-indigo-500 hover:bg-indigo-700 dark:hover:bg-indigo-600 rounded-xl shadow-md transition-colors flex items-center gap-2">
          <Download class="size-3 md:size-4" /> PC에 저장하기
        </button>
      </div>
    </div>
  </div>

  <!-- 토스트 알림 -->
  <Transition name="toast">
    <div v-if="toast.show"
      class="fixed bottom-6 right-6 z-50 px-4 py-3 rounded-xl shadow-lg text-sm font-bold text-white flex items-center gap-2 bg-red-600">
      <AlertTriangle class="size-4" />
      {{ toast.message }}
    </div>
  </Transition>

  <!-- 출력용 숨김 DIV (PC에서 PDF 저장용이므로 변경 없이 유지) -->
  <div id="print-only-report" style="padding: 40px; font-family: 'Malgun Gothic', sans-serif; background: white; display: none;">
    <h1 style="text-align: center; font-size: 28px; border-bottom: 2px solid #000; padding-bottom: 20px; margin-bottom: 20px;">AI 근무 분석 리포트</h1>
    <div style="display: flex; justify-content: space-between; font-size: 12px; color: #666;">
      <span>대상: {{ userName }}님</span>
      <span>출력일: {{ new Date().toLocaleDateString() }}</span>
    </div>

    <div style="margin-top: 30px; padding: 20px; background: #f9f9f9; border: 1px solid #eee;" v-if="stats?.has_data">
      <p style="margin: 5px 0">● 이번 달 출석: {{ stats.summary.total_days }}일</p>
      <p style="margin: 5px 0">● 평균 출근 시간: {{ stats.summary.avg_check_in }}</p>
      <p style="margin: 5px 0">● 총 근무 시간: {{ stats.summary.total_work_hours }}시간</p>
    </div>

    <div style="margin-top: 30px; line-height: 1.8; font-size: 14px; text-align: justify;" class="print-content prose max-w-none" v-html="formattedAiReport"></div>

    <div style="margin-top: 50px; border-top: 1px solid #eee; padding-top: 20px; text-align: center; font-size: 12px; color: #999;">
      본 보고서는 AI 매니저 Checkine 시스템에 의해 자동으로 생성되었습니다.
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import {
  Sparkles, Calendar, Clock, Zap, BarChart3,
  Download, FileText, Bot, Loader2, AlertTriangle
} from "lucide-vue-next";
import { marked } from "marked";
import html2pdf from "html2pdf.js";
import http from '@/api/axios';
import { useAuthStore } from "@/stores/auth"; // ✅ Store 연동 추가

const authStore = useAuthStore();

const stats = ref(null);

// ✅ 수정: Store에서 우선순위로 가져오도록 일관성 유지
const userId = computed(() => authStore.userId || localStorage.getItem("user_id"));
const userName = ref(authStore.userName || localStorage.getItem("user_name") || "사용자");

const isPreviewOpen = ref(false);
const pdfUrl = ref("");
const isGenerating = ref(false);

const isGeneratingScrum = ref(false);
const weeklyScrumContent = ref("");

const toast = ref({ show: false, message: '' });
const showToast = (message) => {
  toast.value = { show: true, message };
  setTimeout(() => { toast.value.show = false; }, 3500);
};

const formattedWeeklyScrum = computed(() => {
  if (!weeklyScrumContent.value) return "";
  return marked.parse(weeklyScrumContent.value, { breaks: true, gfm: true });
});

// 1️⃣ 주간 스크럼 API 호출 (GET)
const fetchWeeklyScrum = async () => {
  if (!userId.value) return;
  isGeneratingScrum.value = true;
  try {
    const res = await http.get(`/api/attendance/weekly-report/${userId.value}`);
    const data = res.data;

    // ✅ 수정: Axios에는 .ok가 없습니다. 성공 시 바로 이어서 실행됩니다.
    if (data.has_data) {
      weeklyScrumContent.value = data.report_content;
    } else {
      showToast(data.message || "주간 기록을 불러올 수 없습니다.");
    }
  } catch (error) {
    console.error("주간 스크럼 생성 중 오류:", error);
    const errorMsg = error.response?.data?.detail || "보고서 생성 중 문제가 발생했습니다.";
    showToast(errorMsg);
  } finally {
    isGeneratingScrum.value = false;
  }
};

const summaryItems = computed(() => {
  if (!stats.value?.has_data || !stats.value.summary) return [];
  const s = stats.value.summary;
  return [
    { label: "출석일", value: `${s.total_days}일`, icon: Calendar, color: "text-violet-500" },
    { label: "평균 출근", value: s.avg_check_in, icon: Clock, color: "text-blue-500" },
    { label: "총 근무", value: `${s.total_work_hours}h`, icon: Zap, color: "text-amber-500" },
    { label: "평균 근무", value: `${s.avg_work_hours}h`, icon: BarChart3, color: "text-green-500" },
    { label: "지각", value: `${s.late_count ?? 0}회`, icon: AlertTriangle, color: "text-red-500" },
    { label: "조퇴", value: `${s.early_leave_count ?? 0}회`, icon: AlertTriangle, color: "text-amber-500" },
  ];
});

const formattedAiReport = computed(() => {
  if (!stats.value?.ai_report) return "";
  return marked.parse(stats.value.ai_report, { breaks: true, gfm: true });
});

const openPreview = async () => {
  isGenerating.value = true;
  const element = document.getElementById("print-only-report");
  element.style.display = "block";

  const options = {
    margin: [15, 15],
    filename: `AI_Report_${userId.value}.pdf`, // .value 추가
    image: { type: "jpeg", quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true },
    jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
    pagebreak: { mode: ["avoid-all", "css", "legacy"] }
  };

  try {
    const blobUrl = await html2pdf().set(options).from(element).outputPdf("bloburl");
    pdfUrl.value = blobUrl;
    isPreviewOpen.value = true;
  } catch (error) {
    console.error("PDF 미리보기 생성 중 오류:", error);
    showToast("미리보기를 생성하지 못했습니다.");
  } finally {
    element.style.display = "none";
    isGenerating.value = false;
  }
};

const downloadPDF = () => {
  if (!pdfUrl.value) return;
  const a = document.createElement('a');
  a.href = pdfUrl.value;
  a.download = `AI_Report_${userName.value}_${new Date().toISOString().slice(0, 10)}.pdf`;
  a.click();
};

// 2️⃣ 초기 데이터 로드 (onMounted)
onMounted(async () => {
  if (!userId.value) return;
  try {
    const res = await http.get(`/api/attendance/stats/${userId.value}`);
    const data = res.data;
    
    stats.value = data;
    if (data.user_name) userName.value = data.user_name;
  } catch (error) {
    console.error("통계 데이터 로드 실패:", error);
    showToast("통계 데이터를 불러오지 못했습니다. 잠시 후 다시 시도해 주세요.");
  }
});
</script>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.3s ease; }
.toast-enter-from, .toast-leave-to { opacity: 0; transform: translateY(10px); }

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #e0e7ff;
  border-radius: 10px;
}
:deep(.print-content p),
:deep(.print-content li),
:deep(.print-content h2),
:deep(.print-content h3) {
  page-break-inside: avoid !important;
  break-inside: avoid !important;
  display: block;
}
</style>
