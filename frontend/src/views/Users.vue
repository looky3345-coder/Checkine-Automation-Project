<template>
  <!-- 💡 수정 1: 모바일 전체 여백 축소 -->
  <div class="max-w-6xl mx-auto space-y-4 md:space-y-6 animate-fade-in-up">
    
    <!-- 💡 수정 2: 모바일에서는 제목과 버튼이 위아래로 배치되도록 flex-col 적용 -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 md:gap-0">
      <div>
        <h1 class="text-xl md:text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">Users Management</h1>
        <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">팀원들의 오늘 근태 현황을 실시간으로 모니터링합니다.</p>
      </div>
      
      <!-- 💡 수정 3: 모바일에서 버튼을 꽉 차게(w-full) 만들고 텍스트 크기 조절 -->
      <button @click="fetchUsers"
        class="w-full sm:w-auto justify-center flex items-center gap-2 px-4 py-2.5 md:py-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 hover:bg-zinc-50 dark:hover:bg-zinc-700 rounded-lg md:rounded-xl text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300 transition-colors shadow-sm">
        <RefreshCw class="size-3.5 md:size-4" :class="{ 'animate-spin text-blue-600 dark:text-blue-400': isLoading }" />
        새로고침
      </button>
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
      
      <!-- 💡 수정 5: 터치로 가로 스크롤 시 스크롤바가 예쁘게 보이도록 custom-scrollbar 추가 (선택사항) -->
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
            </tr>
          </thead>
          <tbody class="divide-y divide-zinc-100 dark:divide-zinc-700/50">
            <tr v-if="users.length === 0" class="bg-white dark:bg-zinc-800 transition-colors">
              <td colspan="5" class="p-6 md:p-8 text-center text-xs md:text-sm text-zinc-400 dark:text-zinc-500">등록된 팀원이 없습니다.</td>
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
              <td class="p-3 md:p-4 text-xs md:text-sm font-medium text-zinc-700 dark:text-zinc-300">{{ user.check_in_time }}</td>
              <td class="p-3 md:p-4 text-xs md:text-sm font-medium text-zinc-700 dark:text-zinc-300">{{ user.check_out_time }}</td>

              <td class="p-3 md:p-4 text-xs md:text-sm text-zinc-500 dark:text-zinc-400">
                {{ user.work_seconds > 0 ? (user.work_seconds / 3600).toFixed(1) + '시간' : '-' }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { Users, Briefcase, RefreshCw } from 'lucide-vue-next';
import http from '@/api/axios'

const users = ref([]);
const isLoading = ref(false);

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
