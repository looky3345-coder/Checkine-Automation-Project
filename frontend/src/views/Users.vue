<template>
  <div class="max-w-6xl mx-auto space-y-6 animate-fade-in-up">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">Users Management</h1>
        <p class="text-sm text-zinc-500 dark:text-zinc-400 mt-1 transition-colors">팀원들의 오늘 근태 현황을 실시간으로 모니터링합니다.</p>
      </div>
      <button @click="fetchUsers" class="flex items-center gap-2 px-4 py-2 bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 hover:bg-zinc-50 dark:hover:bg-zinc-700 rounded-lg text-sm font-bold text-zinc-700 dark:text-zinc-300 transition-colors shadow-sm">
        <RefreshCw class="size-4" :class="{'animate-spin text-blue-600 dark:text-blue-400': isLoading}" />
        새로고침
      </button>
    </div>

    <div class="grid grid-cols-1 md:grid-cols-4 gap-4">
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-5 rounded-2xl shadow-sm flex items-center gap-4 transition-colors">
        <div class="bg-blue-50 dark:bg-blue-900/30 p-3 rounded-full text-blue-600 dark:text-blue-400 transition-colors">
          <Users class="size-6" />
        </div>
        <div>
          <p class="text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider">전체 팀원</p>
          <p class="text-2xl font-black text-zinc-900 dark:text-zinc-100">{{ users.length }}명</p>
        </div>
      </div>
      <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 p-5 rounded-2xl shadow-sm flex items-center gap-4 transition-colors">
        <div class="bg-emerald-50 dark:bg-emerald-900/30 p-3 rounded-full text-emerald-600 dark:text-emerald-400 transition-colors">
          <Briefcase class="size-6" />
        </div>
        <div>
          <p class="text-[11px] font-bold text-zinc-400 dark:text-zinc-500 uppercase tracking-wider">업무 중</p>
          <p class="text-2xl font-black text-zinc-900 dark:text-zinc-100">{{ workingCount }}명</p>
        </div>
      </div>
    </div>

    <div class="bg-white dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-2xl shadow-sm overflow-hidden transition-colors">
      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-zinc-50 dark:bg-zinc-900/50 border-b border-zinc-200 dark:border-zinc-700 transition-colors">
              <th class="p-4 text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">팀원 정보</th>
              <th class="p-4 text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">현재 상태</th>
              <th class="p-4 text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">출근 시간</th>
              <th class="p-4 text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">퇴근 시간</th>
              <th class="p-4 text-xs font-bold text-zinc-500 dark:text-zinc-400 uppercase tracking-wider">근무 시간</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-zinc-100 dark:divide-zinc-700/50">
            <tr v-if="users.length === 0" class="bg-white dark:bg-zinc-800 transition-colors">
              <td colspan="5" class="p-8 text-center text-zinc-400 dark:text-zinc-500">등록된 팀원이 없습니다.</td>
            </tr>
            <tr v-for="user in users" :key="user.id" class="bg-white dark:bg-zinc-800 hover:bg-zinc-50/50 dark:hover:bg-zinc-700/30 transition-colors">
              <td class="p-4 flex items-center gap-3">
                <div class="size-10 rounded-full bg-zinc-100 dark:bg-zinc-700 border border-zinc-200 dark:border-zinc-600 flex items-center justify-center text-zinc-500 dark:text-zinc-400 font-bold overflow-hidden shrink-0 transition-colors">
                  <img 
                    v-if="user.picture" 
                    :src="user.picture" 
                    alt="Profile" 
                    class="size-full object-cover"
                    referrerpolicy="no-referrer" 
                  />
                  <span v-else>{{ user.name.charAt(0) }}</span>
                </div>
                <div>
                  <p class="font-bold text-zinc-800 dark:text-zinc-100">{{ user.name }}</p>
                  <p class="text-xs text-zinc-500 dark:text-zinc-400">{{ user.email }}</p>
                </div>
              </td>
              
              <td class="p-4">
                <span class="px-3 py-1 text-xs font-bold rounded-full border transition-colors"
                      :class="{
                        'bg-zinc-100 dark:bg-zinc-700/50 text-zinc-500 dark:text-zinc-400 border-zinc-200 dark:border-zinc-600': user.status === 'BEFORE_WORK',
                        'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 border-blue-200 dark:border-blue-800/50': user.status === 'WORKING',
                        'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400 border-emerald-200 dark:border-emerald-800/50': user.status === 'DONE'
                      }">
                  {{ getStatusText(user.status) }}
                </span>
              </td>
              
              <td class="p-4 font-medium text-zinc-700 dark:text-zinc-300">{{ user.check_in_time }}</td>
              <td class="p-4 font-medium text-zinc-700 dark:text-zinc-300">{{ user.check_out_time }}</td>
              
              <td class="p-4 text-sm text-zinc-500 dark:text-zinc-400">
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

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const users = ref([]);
const isLoading = ref(false);

const workingCount = computed(() => users.value.filter(u => u.status === 'WORKING').length);

const getStatusText = (status) => {
  const map = { 'BEFORE_WORK': '출근 전', 'WORKING': '업무 중', 'DONE': '퇴근 완료' };
  return map[status] || status;
};

const fetchUsers = async () => {
  isLoading.value = true;
  try {
    const res = await fetch(`${API_BASE_URL}/api/admin/users/today`);
    users.value = await res.json();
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
.animate-fade-in-up { animation: fadeInUp 0.5s ease-out forwards; }
@keyframes fadeInUp { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
</style>