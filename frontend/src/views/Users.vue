<template>
  <!-- 💡 수정 1: 모바일 전체 여백 축소 -->
  <div class="max-w-6xl mx-auto space-y-4 md:space-y-6 animate-fade-in-up">
    
    <!-- 💡 수정 2: 모바일에서는 제목과 버튼이 위아래로 배치되도록 flex-col 적용 -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 md:gap-0">
      <div>
        <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">직원 관리</h1>
        <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">팀원들의 오늘 근태 현황을 실시간으로 모니터링합니다.</p>
      </div>
      
      <div class="flex gap-2 w-full sm:w-auto">
        <button @click="fetchUsers"
          class="flex-1 sm:flex-none justify-center flex items-center gap-2 px-4 py-2.5 md:py-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 hover:bg-zinc-50 dark:hover:bg-zinc-700 rounded-lg md:rounded-xl text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300 transition-colors shadow-sm">
          <RefreshCw class="size-3.5 md:size-4" :class="{ 'animate-spin text-blue-600 dark:text-blue-400': isLoading }" />
          새로고침
        </button>
        <button @click="showExportModal = true"
          class="flex-1 sm:flex-none justify-center flex items-center gap-2 px-4 py-2.5 md:py-2 bg-emerald-600 hover:bg-emerald-700 rounded-lg md:rounded-xl text-xs md:text-sm font-bold text-white transition-colors shadow-sm">
          <FileDown class="size-3.5 md:size-4" />
          엑셀 내보내기
        </button>
      </div>
    </div>

    <!-- 💡 수정 4: 모바일에서 카드가 나란히 2개씩 보이도록 grid-cols-2 적용 -->
    <!-- (데이터가 2개뿐이라 세로로 쌓으면 공간 낭비가 심합니다!) -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
      
      <div
        class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-3 md:p-5 rounded-xl md:rounded-2xl shadow-sm flex flex-col md:flex-row items-start md:items-center gap-2 md:gap-4 transition-colors">
        <div class="bg-blue-50 dark:bg-blue-900/30 p-2 md:p-3 rounded-xl md:rounded-full text-blue-600 dark:text-blue-400 transition-colors shrink-0">
          <Users class="size-5 md:size-6" />
        </div>
        <div>
          <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider">전체 팀원</p>
          <p class="text-lg md:text-2xl font-black text-zinc-900 dark:text-zinc-100">{{ users.length }}명</p>
        </div>
      </div>
      
      <div
        class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-3 md:p-5 rounded-xl md:rounded-2xl shadow-sm flex flex-col md:flex-row items-start md:items-center gap-2 md:gap-4 transition-colors">
        <div
          class="bg-emerald-50 dark:bg-emerald-900/30 p-2 md:p-3 rounded-xl md:rounded-full text-emerald-600 dark:text-emerald-400 transition-colors shrink-0">
          <Briefcase class="size-5 md:size-6" />
        </div>
        <div>
          <p class="text-[10px] md:text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider">업무 중</p>
          <p class="text-lg md:text-2xl font-black text-zinc-900 dark:text-zinc-100">{{ workingCount }}명</p>
        </div>
      </div>
    </div>

    <div
      class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl md:rounded-2xl shadow-sm overflow-hidden transition-colors">
      
      <p class="sm:hidden text-[10px] text-zinc-400 dark:text-zinc-500 text-right px-3 pt-2 pb-0">← 좌우로 스크롤하세요</p>
      <div class="overflow-x-auto custom-scrollbar">
        
        <!-- 💡 수정 6: whitespace-nowrap을 추가해 표 안의 글씨가 찌그러지며 줄바꿈되는 것을 원천 차단 -->
        <table class="w-full text-left border-collapse whitespace-nowrap">
          <thead>
            <tr class="bg-zinc-50 dark:bg-zinc-900/50 border-b border-zinc-200 dark:border-zinc-700 transition-colors">
              <!-- 💡 수정 7: 테이블 패딩(p-3) 및 글씨 크기를 모바일에 맞게 다이어트 -->
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">팀원 정보</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">현재 상태</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">출근 시간</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">퇴근 시간</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">근무 시간</th>
              <th class="p-3 md:p-4 text-[10px] md:text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">관리</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-zinc-100 dark:divide-zinc-700/50">
            <tr v-if="users.length === 0" class="bg-white dark:bg-zinc-800 transition-colors">
              <td colspan="6" class="p-6 md:p-8 text-center text-xs md:text-sm text-zinc-400 dark:text-zinc-500">등록된 팀원이 없습니다.</td>
            </tr>
            <tr v-for="user in users" :key="user.id"
              class="bg-white dark:bg-zinc-800 hover:bg-zinc-50/50 dark:hover:bg-zinc-700/30 transition-colors">
              
              <!-- 프로필 영역 -->
              <td class="p-3 md:p-4 flex items-center gap-2 md:gap-3">
                <div
                  class="size-8 md:size-10 rounded-full bg-zinc-100 dark:bg-zinc-700 border border-zinc-200 dark:border-zinc-600 flex items-center justify-center text-zinc-500 dark:text-zinc-400 font-bold overflow-hidden shrink-0 transition-colors">
                  <img v-if="user.picture" :src="resolveProfilePicture(user.picture)" alt="Profile" class="size-full object-cover" referrerpolicy="no-referrer" />
                  <span v-else class="text-xs md:text-base">{{ user.name.charAt(0) }}</span>
                </div>
                <div>
                  <p class="text-sm md:text-base font-bold text-zinc-800 dark:text-zinc-100">{{ user.name }}</p>
                  <p class="text-[10px] md:text-xs text-zinc-500 dark:text-zinc-400">{{ user.email }}</p>
                </div>
              </td>

              <!-- 상태 뱃지 영역 -->
              <td class="p-3 md:p-4">
                <span class="px-2 md:px-3 py-1 text-[10px] md:text-xs font-bold rounded-full border transition-colors" :class="{
                  'bg-zinc-100 dark:bg-zinc-700/50 text-zinc-500 dark:text-zinc-400 border-zinc-200 dark:border-zinc-600': user.status === 'BEFORE_WORK',
                  'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 border-blue-200 dark:border-blue-800/50': user.status === 'WORKING',
                  'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 border-emerald-200 dark:border-emerald-800/50': user.status === 'DONE'
                }">
                  {{ getStatusText(user.status) }}
                </span>
              </td>

              <!-- 시간 텍스트 영역 -->
              <td class="p-3 md:p-4 text-xs md:text-sm font-medium text-zinc-700 dark:text-zinc-300">
                {{ user.check_in_time }}
                <span v-if="user.is_late" class="ml-1 text-[10px] font-bold text-red-500">지각</span>
              </td>
              <td class="p-3 md:p-4 text-xs md:text-sm font-medium text-zinc-700 dark:text-zinc-300">
                {{ user.check_out_time }}
                <span v-if="user.is_early_leave" class="ml-1 text-[10px] font-bold text-amber-500">조퇴</span>
              </td>

              <td class="p-3 md:p-4 text-xs md:text-sm text-zinc-500 dark:text-zinc-400">
                {{ user.work_seconds > 0 ? (user.work_seconds / 3600).toFixed(1) + '시간' : '-' }}
              </td>

              <td class="p-3 md:p-4">
                <button v-if="user.attendance_id" @click="openEditModal(user)"
                  class="text-[10px] md:text-xs px-2 py-1 rounded-lg bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-600 transition-colors font-medium">
                  수정
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <!-- 출퇴근 기록 수정 모달 -->
    <div v-if="editTarget" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div class="bg-white dark:bg-zinc-900 rounded-2xl shadow-xl w-full max-w-sm p-6 space-y-4">
        <div class="flex items-center justify-between">
          <div>
            <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100">출퇴근 기록 수정</h3>
            <p class="text-xs text-zinc-500 dark:text-zinc-400 mt-0.5">{{ editTarget.name }} · 오늘</p>
          </div>
          <button @click="editTarget = null" class="text-zinc-400 hover:text-zinc-600 dark:hover:text-zinc-200">
            <X class="size-5" />
          </button>
        </div>

        <div class="grid grid-cols-2 gap-4">
          <div>
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase mb-1 block">출근 시간</label>
            <input type="time" v-model="editForm.check_in_time"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
          <div>
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase mb-1 block">퇴근 시간</label>
            <input type="time" v-model="editForm.check_out_time"
              class="w-full px-3 py-2 text-sm rounded-lg border border-zinc-200 dark:border-zinc-700 bg-white dark:bg-zinc-800 text-zinc-800 dark:text-zinc-100 focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>
        </div>

        <div class="flex gap-4">
          <label class="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" v-model="editForm.is_late" class="rounded" />
            <span class="text-sm text-zinc-700 dark:text-zinc-300">지각</span>
          </label>
          <label class="flex items-center gap-2 cursor-pointer">
            <input type="checkbox" v-model="editForm.is_early_leave" class="rounded" />
            <span class="text-sm text-zinc-700 dark:text-zinc-300">조퇴</span>
          </label>
        </div>

        <div class="flex gap-3 pt-2">
          <button @click="editTarget = null"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 hover:bg-zinc-200 dark:hover:bg-zinc-700 transition-colors">
            취소
          </button>
          <button @click="saveEdit" :disabled="isSaving"
            class="flex-1 py-2.5 text-sm font-bold rounded-xl bg-blue-600 hover:bg-blue-700 text-white transition-colors disabled:opacity-50">
            {{ isSaving ? '저장 중...' : '저장' }}
          </button>
        </div>
      </div>
    </div>

    <!-- 토스트 -->
    <Transition name="toast">
      <div v-if="toast.show"
        class="fixed bottom-6 right-6 z-50 px-4 py-3 rounded-xl shadow-lg text-sm font-bold text-white flex items-center gap-2"
        :class="toast.type === 'success' ? 'bg-emerald-600' : 'bg-red-600'">
        {{ toast.message }}
      </div>
    </Transition>
  </div>

  <!-- 엑셀 내보내기 모달 -->
  <Teleport to="body">
    <div v-if="showExportModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-zinc-900/40 dark:bg-zinc-900/80 backdrop-blur-sm">
      <div class="bg-white dark:bg-zinc-800 p-6 rounded-2xl shadow-2xl max-w-sm w-full border border-transparent dark:border-zinc-700">
        <h3 class="text-base font-bold text-zinc-800 dark:text-zinc-100 mb-4">근태 엑셀 내보내기</h3>
        <div class="space-y-3">
          <div class="flex items-center gap-2">
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 w-10 shrink-0">연도</label>
            <select v-model="exportYear"
              class="flex-1 px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none">
              <option v-for="y in exportYears" :key="y" :value="y">{{ y }}년</option>
            </select>
          </div>
          <div class="flex items-center gap-2">
            <label class="text-xs font-bold text-zinc-500 dark:text-zinc-400 w-10 shrink-0">월</label>
            <select v-model="exportMonth"
              class="flex-1 px-3 py-2 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-[16px] focus:border-blue-500 outline-none">
              <option v-for="m in 12" :key="m" :value="m">{{ m }}월</option>
            </select>
          </div>
        </div>
        <div class="flex gap-2 mt-5">
          <button @click="showExportModal = false"
            class="flex-1 py-2.5 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 rounded-xl font-bold text-sm transition-colors">
            취소
          </button>
          <button @click="downloadExcel" :disabled="isExporting"
            class="flex-[2] py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-xl font-bold text-sm flex items-center justify-center gap-2 transition-all disabled:opacity-70">
            <Loader2 v-if="isExporting" class="size-4 animate-spin" />
            <FileDown v-else class="size-4" />
            {{ isExporting ? '생성 중...' : '다운로드' }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { Users, Briefcase, RefreshCw, X, FileDown, Loader2 } from 'lucide-vue-next';
import http from '@/api/axios'

const users = ref([]);
const isLoading = ref(false);
const isSaving = ref(false);
const editTarget = ref(null);
const editForm = ref({ check_in_time: '', check_out_time: '', is_late: false, is_early_leave: false });
const toast = ref({ show: false, message: '', type: 'success' });

const showExportModal = ref(false);
const isExporting = ref(false);
const now = new Date();
const exportYear = ref(now.getFullYear());
const exportMonth = ref(now.getMonth() + 1);
const exportYears = Array.from({ length: 3 }, (_, i) => now.getFullYear() - i);

const downloadExcel = async () => {
  isExporting.value = true;
  try {
    const res = await http.get('/api/admin/export/attendance', {
      params: { year: exportYear.value, month: exportMonth.value },
      responseType: 'blob',
    });
    const url = URL.createObjectURL(new Blob([res.data]));
    const a = document.createElement('a');
    a.href = url;
    a.download = `근태_${exportYear.value}년_${String(exportMonth.value).padStart(2, '0')}월.xlsx`;
    a.click();
    URL.revokeObjectURL(url);
    showExportModal.value = false;
    showToast('엑셀 파일이 다운로드되었습니다.');
  } catch {
    showToast('다운로드에 실패했습니다.', 'error');
  } finally {
    isExporting.value = false;
  }
};

const showToast = (message, type = 'success') => {
  toast.value = { show: true, message, type };
  setTimeout(() => { toast.value.show = false; }, 3000);
};

const openEditModal = (user) => {
  editTarget.value = user;
  editForm.value = {
    check_in_time: user.check_in_time !== '--:--' ? user.check_in_time : '',
    check_out_time: user.check_out_time !== '--:--' ? user.check_out_time : '',
    is_late: user.is_late || false,
    is_early_leave: user.is_early_leave || false,
  };
};

const saveEdit = async () => {
  isSaving.value = true;
  try {
    await http.patch(`/api/admin/attendance/${editTarget.value.attendance_id}`, {
      check_in_time: editForm.value.check_in_time,
      check_out_time: editForm.value.check_out_time || '--:--',
      is_late: editForm.value.is_late,
      is_early_leave: editForm.value.is_early_leave,
    });
    editTarget.value = null;
    showToast('출퇴근 기록이 수정되었습니다.');
    await fetchUsers();
  } catch {
    showToast('수정에 실패했습니다.', 'error');
  } finally {
    isSaving.value = false;
  }
};

// 상대경로(/static/...)를 절대경로로 변환 (업로드된 프로필 사진 처리)
const resolveProfilePicture = (picture) => {
  if (!picture) return null;
  if (!picture.startsWith('http')) {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || '';
    return `${baseUrl}${picture}`;
  }
  return picture;
};

const workingCount = computed(() => users.value.filter(u => u.status === 'WORKING').length);

const getStatusText = (status) => {
  const map = { 'BEFORE_WORK': '출근 전', 'WORKING': '업무 중', 'DONE': '퇴근 완료' };
  return map[status] || status;
};

const fetchUsers = async () => {
  isLoading.value = true;
  try {
    const res = await http.get('/api/admin/users/today');
    users.value = res.data;
  } catch (error) {
    console.error("유저 데이터 로딩 실패:", error);
  } finally {
    setTimeout(() => { isLoading.value = false; }, 500); // 로딩 애니메이션을 위해 살짝 딜레이
  }
};

onMounted(() => {
  fetchUsers();
});
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.5s ease-out forwards;
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(10px);
  }

  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
