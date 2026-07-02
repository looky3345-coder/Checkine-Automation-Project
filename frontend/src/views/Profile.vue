<template>
  <!-- 💡 수정 1: 모바일에서 상하단 여백(py) 축소 -->
  <div class="max-w-2xl mx-auto animate-fade-in-up py-4 md:py-8 px-4">

    <div class="mb-6 md:mb-8">
      <!-- 💡 수정 2: 텍스트 크기 반응형 (모바일 2xl, PC 3xl) -->
      <h2 class="text-2xl md:text-3xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">내 프로필</h2>
      <p class="text-xs md:text-sm text-zinc-500 dark:text-zinc-400 mt-1 md:mt-2 transition-colors">개인 정보와 계정 설정을 관리하세요.</p>
    </div>

    <!-- 시스템 메시지 알림창 -->
    <div v-if="sysMessage" class="mb-4 md:mb-6 p-3 md:p-4 rounded-xl flex items-center gap-2 md:gap-3 text-xs md:text-sm font-bold transition-all"
      :class="isError ? 'bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400' : 'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400'">
      <CheckCircle2 v-if="!isError" class="size-4 md:size-5" />
      <AlertCircle v-else class="size-4 md:size-5" />
      {{ sysMessage }}
    </div>

    <!-- 💡 수정 3: 카드 모서리를 모바일에서 약간 덜 둥글게 (rounded-2xl) -->
    <div
      class="bg-white dark:bg-zinc-800 rounded-2xl md:rounded-3xl shadow-sm border border-zinc-100 dark:border-zinc-700 overflow-hidden transition-colors">
      
      <!-- 💡 수정 4: 배경 배너 높이를 모바일에서 축소 (h-24) -->
      <div class="h-24 md:h-32 bg-gradient-to-r from-blue-500 to-indigo-600"></div>

      <!-- 💡 수정 5: 카드 내부 좌우 패딩을 모바일에서 축소 (px-5) -->
      <div class="px-5 pb-6 md:px-8 md:pb-8 relative">
        
        <!-- 💡 수정 6: 겹쳐진 프로필 사진의 위치와 크기 반응형 조절 -->
        <div class="absolute -top-10 left-5 md:-top-12 md:left-8">
          <!-- 모바일 size-20, PC size-24 -->
          <div
            class="relative size-20 md:size-24 rounded-full border-4 border-white dark:border-zinc-800 bg-blue-50 dark:bg-zinc-700 shadow-md overflow-hidden flex items-center justify-center group transition-colors">
            <img v-if="imagePreview || authStore.userPicture" :src="imagePreview || authStore.userPicture" class="size-full object-cover" referrerpolicy="no-referrer" />
            <span v-else class="text-2xl md:text-3xl font-bold text-blue-600 dark:text-blue-400">
              {{ authStore.userName?.charAt(0) }}
            </span>

            <input type="file" ref="fileInput" @change="handleImageSelect" accept="image/*" class="hidden" />

            <button type="button" @click="triggerFileInput"
              class="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
              <Camera class="size-5 md:size-6 text-white" />
            </button>
          </div>
        </div>

        <!-- 💡 수정 7: 좁은 화면에서 프로필 사진과 권한 뱃지가 겹치지 않도록 mt-10 추가 -->
        <div class="flex justify-end pt-2 md:pt-4 mb-6 md:mb-8 mt-10 md:mt-0">
          <span v-if="authStore.isAdmin"
            class="px-2.5 py-1 md:px-3 bg-purple-50 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400 text-[10px] md:text-xs font-bold rounded-full border border-purple-100 dark:border-purple-800/50 flex items-center gap-1 transition-colors">
            <Shield class="size-3 md:size-3.5" /> 최고 관리자
          </span>
          <span v-else
            class="px-2.5 py-1 md:px-3 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 text-[10px] md:text-xs font-bold rounded-full border border-zinc-200 dark:border-zinc-600 transition-colors">
            일반 사용자
          </span>
        </div>

        <form @submit.prevent="handleUpdateProfile" class="space-y-4 md:space-y-6">
          
          <div class="space-y-1.5 md:space-y-2">
            <label class="text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300">이름 (표시명)</label>
            <div class="relative">
              <User class="absolute left-3.5 md:left-4 top-1/2 -translate-y-1/2 size-4 md:size-5 text-zinc-400 dark:text-zinc-500" />
              <input v-model="formData.name" type="text" required
                class="w-full pl-10 md:pl-12 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-sm focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
            </div>
          </div>

          <!-- 💡 수정 8: 입력 폼들 사이의 간격을 모바일에서 줄임 (gap-4) -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4 md:gap-6">
            <div class="space-y-1.5 md:space-y-2">
              <label class="text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300">권한 등급</label>
              <div
                class="w-full px-3.5 md:px-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl text-sm text-zinc-500 dark:text-zinc-400 cursor-not-allowed flex items-center gap-2 transition-colors">
                <Shield v-if="authStore.isAdmin" class="size-4 text-purple-500 dark:text-purple-400" />
                <User v-else class="size-4 text-zinc-400 dark:text-zinc-500" />
                {{ authStore.isAdmin ? '최고 관리자 (Admin)' : '일반 사용자 (User)' }}
              </div>
            </div>

            <div class="space-y-1.5 md:space-y-2">
              <label class="text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300">연동된 계정 ({{ authStore.loginProvider }})</label>
              <div
                class="w-full px-3.5 md:px-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl text-sm text-zinc-500 dark:text-zinc-400 flex items-center gap-2 cursor-not-allowed transition-colors">
                <Mail class="size-4 dark:text-zinc-500" />
                <span class="truncate">{{ authStore.userEmail }}</span>
              </div>
            </div>

            <div class="space-y-1.5 md:space-y-2">
              <label class="text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300">소속 부서</label>
              <div class="relative">
                <Briefcase class="absolute left-3.5 md:left-4 top-1/2 -translate-y-1/2 size-4 md:size-5 text-zinc-400 dark:text-zinc-500" />
                <input :value="authStore.userDept" readonly
                  class="w-full pl-10 md:pl-12 pr-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 text-zinc-500 dark:text-zinc-400 rounded-xl text-sm cursor-not-allowed outline-none transition-colors" />
              </div>
              <p class="text-[10px] md:text-[11px] text-zinc-400 dark:text-zinc-500 ml-1">* 부서 이동은 관리자에게 문의하세요.</p>
            </div>

            <div class="space-y-1.5 md:space-y-2">
              <label class="text-xs md:text-sm font-bold text-zinc-700 dark:text-zinc-300">직급</label>
              <div class="relative">
                <Award class="absolute left-3.5 md:left-4 top-1/2 -translate-y-1/2 size-4 md:size-5 text-zinc-400 dark:text-zinc-500" />
                <input :value="authStore.userPosition" readonly
                  class="w-full pl-10 md:pl-12 pr-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 text-zinc-500 dark:text-zinc-400 rounded-xl text-sm cursor-not-allowed outline-none transition-colors" />
              </div>
            </div>
          </div>

          <!-- 💡 수정 9: 저장 버튼을 모바일에서 가로로 꽉 차게 변경 (w-full md:w-auto) -->
          <div class="pt-5 md:pt-6 mt-4 border-t border-zinc-100 dark:border-zinc-700 flex justify-end transition-colors">
            <button type="submit" :disabled="isLoading"
              class="w-full md:w-auto px-6 md:px-8 py-3.5 md:py-3 bg-zinc-900 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl font-bold flex justify-center items-center gap-2 transition-all disabled:opacity-70 shadow-md">
              <Loader2 v-if="isLoading" class="size-4 animate-spin" />
              <span v-else>변경사항 저장</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { useAuthStore } from '@/stores/auth';
// 아이콘 추가 임포트: Briefcase, Award 필수!
import { Camera, User, Shield, Mail, CheckCircle2, AlertCircle, Loader2, Briefcase, Award } from 'lucide-vue-next';
import http from '@/api/axios';
const authStore = useAuthStore();

const isLoading = ref(false);
const sysMessage = ref('');
const isError = ref(false);
const fileInput = ref(null);
const selectedFile = ref(null);
const imagePreview = ref(null);

const formData = reactive({
  name: ''
});

onMounted(async () => {
  formData.name = authStore.userName;
  try {
    const res = await http.get('/api/user/me');
    const data = res.data;
    authStore.userDept = data.department || '미지정 부서';
    authStore.userPosition = data.position || '사원';
    authStore.userRole = data.role;
    localStorage.setItem('user_dept', authStore.userDept);
    localStorage.setItem('user_position', authStore.userPosition);
    localStorage.setItem('user_role', authStore.userRole);
  } catch (e) {
    // 조회 실패 시 기존 캐시 값 유지
  }
});

const triggerFileInput = () => {
  fileInput.value.click();
};

const handleImageSelect = (event) => {
  const file = event.target.files[0];
  if (!file) return;

  if (file.size > 5 * 1024 * 1024) {
    showMessage('이미지 크기는 5MB를 초과할 수 없습니다.', true);
    // 선택 취소 처리
    event.target.value = '';
    return;
  }

  selectedFile.value = file;

  const reader = new FileReader();
  reader.onload = (e) => {
    imagePreview.value = e.target.result;
  };
  reader.readAsDataURL(file);
};

const showMessage = (msg, error = false) => {
  sysMessage.value = msg;
  isError.value = error;
  setTimeout(() => { sysMessage.value = ''; }, 3000);
};

const handleUpdateProfile = async () => {
  if (formData.name === authStore.userName && !selectedFile.value) {
    showMessage('변경된 내용이 없습니다.', true);
    return;
  }

  isLoading.value = true;
  sysMessage.value = '';

  try {
    const submitData = new FormData();
    submitData.append('user_id', authStore.userId);
    submitData.append('name', formData.name);

    if (selectedFile.value) {
      submitData.append('profile_image', selectedFile.value);
    }

    // ✅ 수정 1: Axios는 FormData를 넣으면 자동으로 multipart/form-data 헤더를 설정합니다.
    // 별도의 헤더 설정 없이 그대로 던지면 끝!
    const res = await http.put('/api/user/profile', submitData);

    // ✅ 수정 2: Axios는 성공(2xx) 시에만 여기로 옵니다. 
    // res.ok 체크나 res.json() 호출이 아예 필요 없습니다.
    const data = res.data; 

    // ✅ 수정 3: 백엔드 필드명(user_name 등)이 정확한지 확인하세요.
    // 보통 FastAPI에서 snake_case를 쓴다면 data.user_name일 확률이 높습니다.
    const updatedName = data.user_name || data.userName;
    
    authStore.userName = updatedName;
    localStorage.setItem('user_name', updatedName);

    if (data.picture) {
      const rawUrl = data.picture.split('?')[0];
      // 상대경로(/static/...)면 백엔드 API 주소를 앞에 붙여 절대경로로 변환
      const baseUrl = import.meta.env.VITE_API_BASE_URL || '';
      const absoluteUrl = rawUrl.startsWith('http') ? rawUrl : `${baseUrl}${rawUrl}`;
      const finalUrl = `${absoluteUrl}?t=${new Date().getTime()}`;

      authStore.userPicture = finalUrl;
      localStorage.setItem('user_picture', finalUrl);
    }

    selectedFile.value = null;
    imagePreview.value = null;
    if (fileInput.value) fileInput.value.value = '';

    showMessage('프로필 정보가 영구 저장되었습니다!');

  } catch (error) {
    // ✅ 수정 4: 에러 발생 시 서버가 보낸 메시지는 error.response.data에 있습니다.
    console.error("프로필 업데이트 에러 상세:", error);
    const errorMsg = error.response?.data?.detail || '프로필 업데이트에 실패했습니다.';
    showMessage(errorMsg, true);
  } finally {
    isLoading.value = false;
  }
};
</script>

<style scoped>
.animate-fade-in-up {
  animation: fadeInUp 0.4s ease-out forwards;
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
