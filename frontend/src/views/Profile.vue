<template>
  <div class="max-w-2xl mx-auto animate-fade-in-up py-8 px-4">
    
    <div class="mb-8">
      <h2 class="text-3xl font-bold text-zinc-800">내 프로필</h2>
      <p class="text-zinc-500 mt-2">개인 정보와 계정 설정을 관리하세요.</p>
    </div>

    <div v-if="sysMessage" 
         class="mb-6 p-4 rounded-xl flex items-center gap-3 text-sm font-bold transition-all"
         :class="isError ? 'bg-red-50 text-red-600' : 'bg-emerald-50 text-emerald-600'">
      <CheckCircle2 v-if="!isError" class="size-5" />
      <AlertCircle v-else class="size-5" />
      {{ sysMessage }}
    </div>

    <div class="bg-white rounded-3xl shadow-sm border border-zinc-100 overflow-hidden">
      
      <div class="h-32 bg-gradient-to-r from-blue-500 to-indigo-600"></div>
      
      <div class="px-8 pb-8 relative">
        <div class="absolute -top-12 left-8">
          <div class="absolute -top-12 left-8">
          <div class="relative size-24 rounded-full border-4 border-white bg-blue-50 shadow-md overflow-hidden flex items-center justify-center group">
            
            <img v-if="imagePreview || authStore.userPicture" 
                 :src="imagePreview || authStore.userPicture" 
                 class="size-full object-cover" />
            <span v-else class="text-3xl font-bold text-blue-600">{{ authStore.userName.charAt(0) }}</span>
            
            <input type="file" ref="fileInput" @change="handleImageSelect" accept="image/*" class="hidden" />
            
            <button type="button" @click="triggerFileInput" 
                    class="absolute inset-0 bg-black/40 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
              <Camera class="size-6 text-white" />
            </button>
          </div>
        </div>
        </div>

        <div class="flex justify-end pt-4 mb-8">
          <span v-if="authStore.isAdmin" class="px-3 py-1 bg-purple-50 text-purple-600 text-xs font-bold rounded-full border border-purple-100 flex items-center gap-1">
            <Shield class="size-3.5" /> 최고 관리자
          </span>
          <span v-else class="px-3 py-1 bg-zinc-100 text-zinc-600 text-xs font-bold rounded-full border border-zinc-200">
            일반 사용자
          </span>
        </div>

        <form @submit.prevent="handleUpdateProfile" class="space-y-6">
          
          <div class="space-y-2">
            <label class="text-sm font-bold text-zinc-700">이름 (표시명)</label>
            <div class="relative">
              <User class="absolute left-4 top-1/2 -translate-y-1/2 size-5 text-zinc-400" />
              <input v-model="formData.name" type="text" 
                     class="w-full pl-12 pr-4 py-3 bg-zinc-50 border border-zinc-200 rounded-xl text-sm focus:bg-white focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all" />
            </div>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div class="space-y-2">
                <label class="text-sm font-bold text-zinc-700">권한 등급</label>
                <div class="w-full px-4 py-3 bg-zinc-100 border border-zinc-200 rounded-xl text-sm text-zinc-500 cursor-not-allowed flex items-center gap-2">
                    <Shield v-if="authStore.isAdmin" class="size-4 text-purple-500" />
                    <User v-else class="size-4 text-zinc-400" />
                    {{ authStore.isAdmin ? '최고 관리자 (Admin)' : '일반 사용자 (User)' }}
                </div>
                </div>
            
            <div class="space-y-2">
              <label class="text-sm font-bold text-zinc-700">연동된 계정 ({{ authStore.loginProvider }})</label>
              <div class="w-full px-4 py-3 bg-zinc-100 border border-zinc-200 rounded-xl text-sm text-zinc-500 flex items-center gap-2 cursor-not-allowed">
                <Mail class="size-4" />
                {{ authStore.userEmail }}
              </div>
            </div>
            <div class="space-y-2">
                <label class="text-sm font-bold text-zinc-700">소속 부서</label>
                    <div class="relative">
                    <Briefcase class="absolute left-4 top-1/2 -translate-y-1/2 size-5 text-zinc-400" />
                    <input :value="authStore.userDept" readonly
                            class="w-full pl-12 pr-4 py-3 bg-zinc-100 border border-zinc-200 rounded-xl text-sm text-zinc-500 cursor-not-allowed outline-none" />
                    </div>
                <p class="text-[11px] text-zinc-400 ml-1">* 부서 이동은 관리자에게 문의하세요.</p>
            </div>

        <div class="space-y-2">
            <label class="text-sm font-bold text-zinc-700">직급</label>
            <div class="relative">
            <Award class="absolute left-4 top-1/2 -translate-y-1/2 size-5 text-zinc-400" />
            <input :value="authStore.userPosition" readonly
                    class="w-full pl-12 pr-4 py-3 bg-zinc-100 border border-zinc-200 rounded-xl text-sm text-zinc-500 cursor-not-allowed outline-none" />
            </div>
        </div>
          </div>

          <div class="pt-6 border-t border-zinc-100 flex justify-end">
            <button type="submit" :disabled="isLoading"
                    class="px-8 py-3 bg-zinc-900 hover:bg-zinc-800 text-white rounded-xl font-bold flex items-center gap-2 transition-all disabled:opacity-70 shadow-md">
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
import { Camera, User, Shield, Mail, CheckCircle2, AlertCircle, Loader2 } from 'lucide-vue-next';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
const authStore = useAuthStore();

const isLoading = ref(false);
const sysMessage = ref('');
const isError = ref(false);
const fileInput = ref(null);      // 파일 input 태그를 조작하기 위한 참조
const selectedFile = ref(null);   // 사용자가 선택한 실제 파일 데이터
const imagePreview = ref(null);   // 화면에 보여줄 미리보기 URL

// 💡 폼 데이터 초기화: 스토어에 있는 내 이름 가져오기
const formData = reactive({
  name: ''
});

// 💡 1. 카메라 버튼 클릭 시 숨겨진 input 강제 클릭
const triggerFileInput = () => {
  fileInput.value.click();
};

// 💡 2. 파일을 선택했을 때 실행되는 함수 (미리보기 생성)
const handleImageSelect = (event) => {
  const file = event.target.files[0];
  if (!file) return;

  if (file.size > 5 * 1024 * 1024) {
    showMessage('이미지 크기는 5MB를 초과할 수 없습니다.', true);
    return;
  }

  selectedFile.value = file;

  // 👇 변경된 부분: URL.createObjectURL 대신 FileReader 사용
  const reader = new FileReader();
  reader.onload = (e) => {
    imagePreview.value = e.target.result; // 이미지를 긴 텍스트(Base64)로 변환
  };
  reader.readAsDataURL(file);
};

onMounted(() => {
  formData.name = authStore.userName;
});

const showMessage = (msg, error = false) => {
  sysMessage.value = msg;
  isError.value = error;
  setTimeout(() => { sysMessage.value = ''; }, 3000);
};

// 💡 프로필 업데이트 함수 (백엔드 연동)
const handleUpdateProfile = async () => {
  if (formData.name === authStore.userName && !selectedFile.value) {
    showMessage('변경된 내용이 없습니다.', true);
    return;
  }

  isLoading.value = true;
  sysMessage.value = '';

  try {
    // 파일을 전송하기 위해 FormData 객체 생성
    const submitData = new FormData();
    submitData.append('user_id', authStore.userId);
    submitData.append('name', formData.name);
    
    // 선택된 파일이 있다면 FormData에 추가
    if (selectedFile.value) {
      submitData.append('profile_image', selectedFile.value);
    }

    // 💡 백엔드 연동 (주석 해제 후 사용)
    /*
    const res = await fetch(`${API_BASE_URL}/api/user/profile`, {
      method: 'PUT',
      // FormData를 보낼 때는 브라우저가 알아서 Content-Type을 'multipart/form-data'로 
      // 설정하고 Boundary를 추가하므로, headers에 Content-Type을 직접 적지 마세요!
      body: submitData
    });
    
    if (!res.ok) throw new Error('프로필 업데이트에 실패했습니다.');
    
    const responseData = await res.json();
    // 백엔드에서 새로 저장된 이미지 URL을 반환해준다고 가정
    const newImageUrl = responseData.picture_url || imagePreview.value;
    */

    // ----- [임시 성공 처리 (백엔드 연결 전까지)] -----
    await new Promise(resolve => setTimeout(resolve, 800)); 
    const newImageUrl = imagePreview.value || authStore.userPicture;
    // ----------------------------------------------

    // 스토어 & 로컬 스토리지 업데이트
    authStore.userName = formData.name;
    authStore.userPicture = newImageUrl;
    localStorage.setItem('user_name', formData.name);
    if (newImageUrl) localStorage.setItem('user_picture', newImageUrl);
    
    showMessage('프로필이 성공적으로 업데이트되었습니다!');

  } catch (error) {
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