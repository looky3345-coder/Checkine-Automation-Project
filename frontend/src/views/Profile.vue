<template>
  <div class="max-w-2xl mx-auto animate-fade-in-up py-8 px-4">
    
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-zinc-800 dark:text-zinc-100 transition-colors">내 프로필</h2>
      <p class="text-zinc-500 dark:text-zinc-400 mt-2 transition-colors">개인 정보와 계정 설정을 관리하세요.</p>
    </div>

    <div v-if="sysMessage" 
         class="mb-6 p-4 rounded-xl flex items-center gap-3 text-sm font-bold transition-all"
         :class="isError ? 'bg-red-50 dark:bg-red-900/30 text-red-600 dark:text-red-400' : 'bg-emerald-50 dark:bg-emerald-900/30 text-emerald-600 dark:text-emerald-400'">
      <CheckCircle2 v-if="!isError" class="size-5" />
      <AlertCircle v-else class="size-5" />
      {{ sysMessage }}
    </div>

    <div class="bg-white dark:bg-zinc-800 rounded-3xl shadow-sm border border-zinc-100 dark:border-zinc-700 overflow-hidden transition-colors">
      <div class="h-32 bg-gradient-to-r from-blue-500 to-indigo-600"></div>
      
      <div class="px-8 pb-8 relative">
        <div class="absolute -top-12 left-8">
          <div class="relative size-24 rounded-full border-4 border-white dark:border-zinc-800 bg-blue-50 dark:bg-zinc-700 shadow-md overflow-hidden flex items-center justify-center group transition-colors">
            <img v-if="imagePreview || authStore.userPicture" 
                 :src="imagePreview || authStore.userPicture" 
                 class="size-full object-cover" />
            <span v-else class="text-3xl font-bold text-blue-600 dark:text-blue-400">{{ authStore.userName?.charAt(0) }}</span>
            
            <input type="file" ref="fileInput" @change="handleImageSelect" accept="image/*" class="hidden" />
            
            <button type="button" @click="triggerFileInput" 
                    class="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
              <Camera class="size-6 text-white" />
            </button>
          </div>
        </div>

        <div class="flex justify-end pt-4 mb-8">
          <span v-if="authStore.isAdmin" class="px-3 py-1 bg-purple-50 dark:bg-purple-900/30 text-purple-600 dark:text-purple-400 text-xs font-bold rounded-full border border-purple-100 dark:border-purple-800/50 flex items-center gap-1 transition-colors">
            <Shield class="size-3.5" /> 최고 관리자
          </span>
          <span v-else class="px-3 py-1 bg-zinc-100 dark:bg-zinc-700 text-zinc-600 dark:text-zinc-300 text-xs font-bold rounded-full border border-zinc-200 dark:border-zinc-600 transition-colors">
            일반 사용자
          </span>
        </div>

        <form @submit.prevent="handleUpdateProfile" class="space-y-6">
          <div class="space-y-2">
            <label class="text-sm font-bold text-zinc-700 dark:text-zinc-300">이름 (표시명)</label>
            <div class="relative">
              <User class="absolute left-4 top-1/2 -translate-y-1/2 size-5 text-zinc-400 dark:text-zinc-500" />
              <input v-model="formData.name" type="text" required
                     class="w-full pl-12 pr-4 py-3 bg-zinc-50 dark:bg-zinc-900/50 border border-zinc-200 dark:border-zinc-700 text-zinc-900 dark:text-zinc-100 rounded-xl text-sm focus:bg-white dark:focus:bg-zinc-900 focus:border-blue-500 focus:ring-2 focus:ring-blue-100 dark:focus:ring-blue-900/50 outline-none transition-all" />
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-2">
              <label class="text-sm font-bold text-zinc-700 dark:text-zinc-300">권한 등급</label>
              <div class="w-full px-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl text-sm text-zinc-500 dark:text-zinc-400 cursor-not-allowed flex items-center gap-2 transition-colors">
                <Shield v-if="authStore.isAdmin" class="size-4 text-purple-500 dark:text-purple-400" />
                <User v-else class="size-4 text-zinc-400 dark:text-zinc-500" />
                {{ authStore.isAdmin ? '최고 관리자 (Admin)' : '일반 사용자 (User)' }}
              </div>
            </div>
            
            <div class="space-y-2">
              <label class="text-sm font-bold text-zinc-700 dark:text-zinc-300">연동된 계정 ({{ authStore.loginProvider }})</label>
              <div class="w-full px-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 rounded-xl text-sm text-zinc-500 dark:text-zinc-400 flex items-center gap-2 cursor-not-allowed transition-colors">
                <Mail class="size-4 dark:text-zinc-500" />
                {{ authStore.userEmail }}
              </div>
            </div>

            <div class="space-y-2">
              <label class="text-sm font-bold text-zinc-700 dark:text-zinc-300">소속 부서</label>
              <div class="relative">
                <Briefcase class="absolute left-4 top-1/2 -translate-y-1/2 size-5 text-zinc-400 dark:text-zinc-500" />
                <input :value="authStore.userDept" readonly
                        class="w-full pl-12 pr-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 text-zinc-500 dark:text-zinc-400 rounded-xl text-sm cursor-not-allowed outline-none transition-colors" />
              </div>
              <p class="text-[11px] text-zinc-400 dark:text-zinc-500 ml-1">* 부서 이동은 관리자에게 문의하세요.</p>
            </div>

            <div class="space-y-2">
              <label class="text-sm font-bold text-zinc-700 dark:text-zinc-300">직급</label>
              <div class="relative">
                <Award class="absolute left-4 top-1/2 -translate-y-1/2 size-5 text-zinc-400 dark:text-zinc-500" />
                <input :value="authStore.userPosition" readonly
                        class="w-full pl-12 pr-4 py-3 bg-zinc-100 dark:bg-zinc-800 border border-zinc-200 dark:border-zinc-700 text-zinc-500 dark:text-zinc-400 rounded-xl text-sm cursor-not-allowed outline-none transition-colors" />
              </div>
            </div>
          </div>

          <div class="pt-6 border-t border-zinc-100 dark:border-zinc-700 flex justify-end transition-colors">
            <button type="submit" :disabled="isLoading"
                    class="px-8 py-3 bg-zinc-900 dark:bg-white hover:bg-zinc-800 dark:hover:bg-zinc-200 text-white dark:text-zinc-900 rounded-xl font-bold flex items-center gap-2 transition-all disabled:opacity-70 shadow-md">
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

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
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

onMounted(() => {
  formData.name = authStore.userName;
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

    const res = await fetch(`${API_BASE_URL}/api/user/profile`, {
        method: 'PUT',
        body: submitData
    });
    
    if (!res.ok) {
      const errorData = await res.json().catch(() => ({}));
      // 💡 수정 1: errorDetail 이라는 없는 변수 때문에 생길 수 있는 에러 수정
      console.error("서버 에러 상세:", errorData); 
      throw new Error(errorData.detail || '프로필 업데이트에 실패했습니다.');
    }
    
    const data = await res.json();
    authStore.userName = data.userName;
    localStorage.setItem('user_name', data.userName);
    
    if (data.picture) {
        // 💡 이 부분이 반드시 들어가 있어야 브라우저가 새 사진으로 인식합니다!
        const cleanUrl = data.picture.split('?')[0]; 
        const timestamp = new Date().getTime(); // 현재 시간을 밀리초로 가져옴
        const finalUrl = `${cleanUrl}?t=${timestamp}`; // 예: user_1.png?t=1713612345

        authStore.userPicture = finalUrl;
        localStorage.setItem('user_picture', finalUrl);
    }
    
    selectedFile.value = null;
    imagePreview.value = null; 
    if (fileInput.value) fileInput.value.value = '';
    
    showMessage('프로필 정보가 영구 저장되었습니다!');

  } catch (error) {
    console.error("실제 에러 내용:", error);
    showMessage(error.message, true);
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
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>