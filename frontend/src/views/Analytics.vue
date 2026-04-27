<template>
  <div class="max-w-5xl mx-auto space-y-8 animate-fade-in-up">
    <div>
      <h1
        class="text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors tracking-tight"
      >Analytics</h1>
      <p
        class="text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors"
      >나의 근무 패턴과 성실도를 데이터로 확인하세요.</p>
    </div>

    <div v-if="stats" class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
      <div
        v-for="item in summaryItems"
        :key="item.label"
        class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-6 rounded-2xl shadow-sm hover:border-zinc-300 dark:hover:border-zinc-500 transition-colors"
      >
        <div class="flex items-center justify-between mb-3">
          <p
            class="text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider"
          >{{ item.label }}</p>
          <component :is="item.icon" :class="['size-4 transition-colors', item.color]" />
        </div>
        <p
          class="text-2xl font-black text-zinc-900 dark:text-zinc-100 transition-colors"
        >{{ item.value }}</p>
      </div>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div
        class="md:col-span-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-3xl p-8 shadow-sm transition-colors"
      >
        <div class="flex justify-between items-start mb-8">
          <div>
            <h3
              class="text-lg font-bold text-zinc-800 dark:text-zinc-100 transition-colors"
            >최근 근무 시간 트렌드</h3>
            <p
              class="text-xs text-zinc-400 dark:text-zinc-500 mt-1 transition-colors"
            >마우스를 올리면 상세 시간을 확인할 수 있습니다.</p>
          </div>
        </div>

        <div
          class="flex items-end justify-around h-56 border-b border-zinc-100 dark:border-zinc-700/50 pb-2 mt-4 relative transition-colors"
        >
          <div
            v-for="item in stats?.chart_data"
            :key="item.date"
            class="w-12 sm:w-16 flex flex-col items-center justify-end h-full gap-2 group cursor-pointer"
          >
            <div
              class="absolute bottom-full mb-2 opacity-0 group-hover:opacity-100 transition-all pointer-events-none"
            >
              <div
                class="bg-zinc-800 dark:bg-zinc-100 text-white dark:text-zinc-900 text-[10px] px-2 py-1 rounded shadow-xl font-bold transition-colors"
              >{{ item.hours }}시간 근무</div>
            </div>

            <div
              class="w-full bg-violet-400 dark:bg-violet-500/80 rounded-t-lg transition-all duration-500 group-hover:bg-indigo-600 dark:group-hover:bg-indigo-400 group-hover:scale-x-110"
              :style="{ height: `${Math.max((item.hours / 15) * 100, 4)}%` }"
            ></div>
            <span
              class="text-[10px] font-bold text-zinc-400 dark:text-zinc-500 group-hover:text-zinc-800 dark:group-hover:text-zinc-200 transition-colors"
            >{{ item.date }}</span>
          </div>
        </div>
      </div>

      <div
        id="pdf-report-area"
        class="bg-indigo-50 dark:bg-indigo-900/20 border border-indigo-100 dark:border-indigo-800/50 rounded-3xl p-8 shadow-sm relative overflow-hidden flex flex-col h-full min-h-[400px] transition-colors"
      >
        <Sparkles
          class="absolute -top-2 -right-2 size-20 text-indigo-200 dark:text-indigo-800/30 opacity-30 rotate-12 transition-colors"
        />

        <div
          class="flex flex-col flex-1 bg-indigo-50 dark:bg-transparent p-2 rounded-xl transition-colors"
        >
          <h3
            class="text-lg font-bold text-indigo-900 dark:text-indigo-300 mb-6 flex items-center gap-2 z-10 transition-colors"
          >
            <div class="bg-indigo-600 dark:bg-indigo-500/50 p-1.5 rounded-lg transition-colors">
              <Sparkles class="size-4 text-white dark:text-indigo-200" />
            </div>AI 종합 리포트
          </h3>

          <div
            v-if="!stats?.ai_report"
            class="flex-1 flex flex-col items-center justify-center space-y-4 z-10"
          >
            <div
              class="size-10 border-4 border-indigo-100 dark:border-indigo-800/50 border-t-indigo-600 dark:border-t-indigo-400 rounded-full animate-spin transition-colors"
            ></div>
            <p
              class="text-sm font-bold text-indigo-400 dark:text-indigo-500 transition-colors"
            >분석 중...</p>
          </div>

          <div v-else class="flex-1 custom-scrollbar z-10 pr-2">
            <div
              class="text-[0.9rem] text-indigo-800/90 dark:text-indigo-200/90 leading-[1.8] break-keep prose prose-indigo dark:prose-invert max-w-none transition-colors"
              v-html="formattedAiReport"
            ></div>
          </div>
        </div>

        <button
          @click="openPreview"
          :disabled="!stats?.ai_report || isGenerating"
          class="no-print mt-6 w-full py-4 bg-white dark:bg-zinc-800 hover:bg-indigo-600 dark:hover:bg-indigo-500 hover:text-white text-indigo-700 dark:text-indigo-400 border border-indigo-200 dark:border-indigo-800/50 rounded-2xl text-sm font-bold transition-all z-10 shadow-sm flex justify-center items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <span
            v-if="isGenerating"
            class="size-4 border-2 border-indigo-200 dark:border-indigo-700 border-t-indigo-600 dark:border-t-indigo-400 rounded-full animate-spin transition-colors"
          ></span>
          <Download v-else class="size-4" />
          {{ isGenerating ? "PDF 생성 중..." : "상세 분석 PDF 미리보기" }}
        </button>
      </div>
    </div>

    <div
      class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-3xl p-8 shadow-sm transition-colors mt-6"
    >
      <div class="flex justify-between items-start mb-6">
        <div>
          <h3
            class="text-lg font-bold text-zinc-800 dark:text-zinc-100 transition-colors flex items-center gap-2"
          >
            <span class="bg-blue-100 dark:bg-blue-900/50 p-1.5 rounded-lg">
              <FileText class="size-4 text-blue-600 dark:text-blue-400" />
            </span>
            이번 주 주간 스크럼
          </h3>
          <p
            class="text-xs text-zinc-400 dark:text-zinc-500 mt-2 transition-colors"
          >매일 퇴근할 때 남긴 메모를 바탕으로 주간 보고서를 자동 생성합니다.</p>
        </div>

        <button
          @click="fetchWeeklyScrum"
          :disabled="isGeneratingScrum"
          class="px-5 py-2.5 bg-zinc-900 dark:bg-zinc-100 hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl text-sm font-bold transition-all flex items-center gap-2 shadow-sm disabled:opacity-70"
        >
          <Loader2 v-if="isGeneratingScrum" class="size-4 animate-spin" />
          <Sparkles v-else class="size-4" />
          {{
          isGeneratingScrum
          ? "AI가 스크럼 작성 중..."
          : "주간 스크럼 생성하기"
          }}
        </button>
      </div>

      <div
        class="bg-zinc-50 dark:bg-zinc-900/50 rounded-2xl p-6 min-h-[200px] border border-zinc-100 dark:border-zinc-700/50 transition-colors"
      >
        <div
          v-if="!weeklyScrumContent"
          class="h-full flex flex-col items-center justify-center text-zinc-400 dark:text-zinc-500 space-y-3 opacity-70 py-10"
        >
          <Bot class="size-10" />
          <p class="text-sm font-medium">버튼을 눌러 이번 주 업무를 요약해 보세요!</p>
        </div>

        <div
          v-else
          class="text-[0.9rem] leading-[1.8] break-keep prose prose-zinc dark:prose-invert max-w-none transition-colors"
          v-html="formattedWeeklyScrum"
        ></div>
      </div>
    </div>
  </div>

  <div
    v-if="isPreviewOpen"
    class="fixed inset-0 z-[99999] flex items-center justify-center bg-zinc-900/50 dark:bg-zinc-900/80 backdrop-blur-sm transition-colors"
  >
    <div
      class="bg-white dark:bg-zinc-800 rounded-3xl w-[95%] max-w-4xl h-[85vh] flex flex-col overflow-hidden shadow-2xl animate-fade-in-up transition-colors"
    >
      <div
        class="flex justify-between items-center px-6 py-4 border-b border-zinc-100 dark:border-zinc-700 transition-colors"
      >
        <h2
          class="text-lg font-bold text-zinc-800 dark:text-zinc-100 flex items-center gap-2 transition-colors"
        >
          <span class="bg-indigo-100 dark:bg-indigo-900/50 p-1.5 rounded-lg transition-colors">
            <Download class="size-4 text-indigo-600 dark:text-indigo-400" />
          </span>
          리포트 미리보기
        </h2>
        <button
          @click="isPreviewOpen = false"
          class="text-zinc-400 dark:text-zinc-500 hover:text-zinc-800 dark:hover:text-zinc-300 text-sm font-bold px-3 py-1 bg-zinc-100 dark:bg-zinc-700/50 rounded-lg transition-colors"
        >닫기</button>
      </div>

      <div class="flex-1 bg-zinc-200 dark:bg-zinc-900 p-2 sm:p-4 relative transition-colors">
        <div v-if="!pdfUrl" class="absolute inset-0 flex items-center justify-center">
          <p class="text-zinc-500 dark:text-zinc-400 font-bold transition-colors">문서를 불러오는 중입니다...</p>
        </div>
        <iframe
          v-else
          :src="pdfUrl"
          class="w-full h-full border-0 rounded-xl shadow-inner bg-white"
        ></iframe>
      </div>

      <div
        class="p-4 border-t border-zinc-100 dark:border-zinc-700 flex justify-end gap-3 bg-white dark:bg-zinc-800 transition-colors"
      >
        <button
          @click="isPreviewOpen = false"
          class="px-5 py-2.5 text-sm font-bold text-zinc-600 dark:text-zinc-300 bg-zinc-100 dark:bg-zinc-700 hover:bg-zinc-200 dark:hover:bg-zinc-600 rounded-xl transition-colors"
        >취소</button>
        <button
          @click="downloadPDF"
          class="px-5 py-2.5 text-sm font-bold text-white bg-indigo-600 dark:bg-indigo-500 hover:bg-indigo-700 dark:hover:bg-indigo-600 rounded-xl shadow-md transition-colors flex items-center gap-2"
        >
          <Download class="size-4" />PC에 저장하기
        </button>
      </div>
    </div>
  </div>

<div
  id = "print-only-report"
  style="
    padding: 40px;
    font-family: 'Malgun Gothic', sans-serif;
    background: white;
    display: none;
  "
>
      <h1
        style="
          text-align: center;
          font-size: 28px;
          border-bottom: 2px solid #000;
          padding-bottom: 20px;
          margin-bottom: 20px;
        "
      >AI 근무 분석 리포트</h1>
      <div
        style="
          display: flex;
          justify-content: space-between;
          font-size: 12px;
          color: #666;
        "
      >
        <span>대상: {{ userName }}님</span>
        <span>출력일: {{ new Date().toLocaleDateString() }}</span>
      </div>

      <div
        style="
          margin-top: 30px;
          padding: 20px;
          background: #f9f9f9;
          border: 1px solid #eee;
        "
        v-if="stats"
      >
        <p style="margin: 5px 0">● 이번 달 출석: {{ stats.summary.total_days }}일</p>
        <p style="margin: 5px 0">● 평균 출근 시간: {{ stats.summary.avg_check_in }}</p>
        <p style="margin: 5px 0">● 총 근무 시간: {{ stats.summary.total_work_hours }}시간</p>
      </div>

      <div
        style="
          margin-top: 30px;
          line-height: 1.8;
          font-size: 14px;
          text-align: justify;
        "
        class="print-content prose max-w-none"
        v-html="formattedAiReport"
      ></div>

      <div
        style="
          margin-top: 50px;
          border-top: 1px solid #eee;
          padding-top: 20px;
          text-align: center;
          font-size: 12px;
          color: #999;
        "
      >본 보고서는 AI 매니저 Checkine 시스템에 의해 자동으로 생성되었습니다.</div>
    </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from "vue";
// 💡 아이콘 import 추가 (FileText, Bot, Loader2)
import {
  Sparkles,
  Calendar,
  Clock,
  Zap,
  BarChart3,
  Download,
  FileText,
  Bot,
  Loader2
} from "lucide-vue-next";
import { marked } from "marked";
import html2pdf from "html2pdf.js";

const stats = ref(null);
const userId = localStorage.getItem("user_id") || "사용자";
// 💡 오류 방지: 데이터를 할당하기 위해 ref로 래핑
const userName = ref(localStorage.getItem("user_name") || "");
const isPreviewOpen = ref(false);
const pdfUrl = ref("");
const isGenerating = ref(false);

// 💡 주간 스크럼 생성을 위한 새로운 상태 변수
const isGeneratingScrum = ref(false);
const weeklyScrumContent = ref("");

const formattedWeeklyScrum = computed(() => {
  if (!weeklyScrumContent.value) return "";
  return marked.parse(weeklyScrumContent.value, { breaks: true, gfm: true });
});

// 💡 주간 스크럼 API 호출 로직
const fetchWeeklyScrum = async () => {
  if (!userId) return;
  isGeneratingScrum.value = true;
  try {
    const res = await fetch(
      `http://localhost:8000/api/attendance/weekly-report/${userId}`
    );
    const data = await res.json();

    if (res.ok && data.has_data) {
      weeklyScrumContent.value = data.report_content;
    } else {
      alert(data.message || "주간 기록을 불러올 수 없습니다.");
    }
  } catch (error) {
    console.error("주간 스크럼 생성 중 오류:", error);
    alert("보고서 생성 중 문제가 발생했습니다. 잠시 후 다시 시도해주세요.");
  } finally {
    isGeneratingScrum.value = false;
  }
};

const openPreview = async () => {
  isGenerating.value = true;

  const element = document.getElementById("print-only-report");
  element.style.display = "block";

  const options = {
    margin: [15, 15],
    filename: `AI_Report_${userId}.pdf`,
    image: { type: "jpeg", quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true },
    jsPDF: { unit: "mm", format: "a4", orientation: "portrait" },
    pagebreak: { mode: ["avoid-all", "css", "legacy"] }
  };

  try {
    const blobUrl = await html2pdf()
      .set(options)
      .from(element)
      .outputPdf("bloburl");
    pdfUrl.value = blobUrl;
    isPreviewOpen.value = true;
  } catch (error) {
    console.error("PDF 미리보기 생성 중 오류:", error);
    alert("미리보기를 생성하지 못했습니다.");
  } finally {
    element.style.display = "none";
    isGenerating.value = false;
  }
};

const summaryItems = computed(() => [
  {
    label: "이번 달 출석",
    value: `${stats.value?.summary.total_days || 0}일`,
    icon: Calendar,
    color: "text-blue-500"
  },
  {
    label: "평균 출근 시간",
    value: stats.value?.summary.avg_check_in || "--:--",
    icon: Clock,
    color: "text-emerald-500"
  },
  {
    label: "총 근무 시간",
    value: `${stats.value?.summary.total_work_hours || 0}시간`,
    icon: Zap,
    color: "text-amber-500"
  },
  {
    label: "일평균 근무",
    value: `${stats.value?.summary.avg_work_hours || 0}시간`,
    icon: BarChart3,
    color: "text-violet-500"
  }
]);

const formattedAiReport = computed(() => {
  const rawReport = stats.value?.ai_report;
  if (!rawReport) return "";
  return marked.parse(rawReport, { breaks: true, gfm: true });
});

const printPDF = async () => {
  const element = document.getElementById("print-only-report");
  element.style.display = "block";

  const options = {
    margin: 15,
    filename: `AI_Report_${userName.value}.pdf`,
    image: { type: "jpg", quality: 0.98 },
    html2canvas: { scale: 2, useCORS: true, logging: false },
    jsPDF: { unit: "mm", format: "a4", orientation: "portrait" }
  };

  try {
    await html2pdf()
      .set(options)
      .from(element)
      .save();
  } catch (error) {
    console.error("PDF 생성 실패:", error);
  } finally {
    element.style.display = "none";
  }
};

const downloadPDF = () => {
  if (!pdfUrl.value) return;

  const link = document.createElement("a");
  link.href = pdfUrl.value;
  link.download = `AI_Report_${userName.value}.pdf`;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
};

onMounted(async () => {
  if (!userId) return;
  try {
    const res = await fetch(
      `http://localhost:8000/api/attendance/stats/${userId}`
    );
    // 💡 잠재적 오류 수정: response 데이터를 변수에 먼저 담고 프로퍼티 접근
    const data = await res.json();
    stats.value = data;
    if (data.user_name) userName.value = data.user_name;
  } catch (error) {
    console.error("통계 데이터 로드 실패:", error);
  }
});
</script>

<style scoped>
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
