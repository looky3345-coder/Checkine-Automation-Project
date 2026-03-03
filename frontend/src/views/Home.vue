<template>
  <div class="flex h-screen w-full bg-white overflow-hidden font-sans antialiased">
    <!-- 사이드바 -->
    <Sidebar 
      :isOpen="isSidebarOpen" 
      :activeItem="activeItem" 
      :navItems="navigationItems"
      :accountItems="settingsItems"
      @update:activeItem="activeItem = $event"
    />

    <!-- 메인 영역 -->
    <div class="flex flex-1 flex-col min-w-0 bg-white relative">
      <Header 
        :activeTitle="activeItem" 
        @toggle="isSidebarOpen = !isSidebarOpen"
      />

      <!-- 콘텐츠 영역 -->
      <main class="flex-1 overflow-y-auto p-6 space-y-6">
        
        <!-- 💡 동적 화면 렌더링 영역 -->
        <!-- Home 메뉴일 때 (소개글 화면) -->
          <div v-if="activeItem === 'Home'" class="flex flex-col items-center justify-center min-h-[75vh] p-4">
            
            <!-- 멋드러진 카드 컨테이너 -->
            <div class="max-w-4xl w-full bg-white rounded-3xl p-10 md:p-14 shadow-[0_8px_30px_rgb(0,0,0,0.04)] border border-zinc-100 relative overflow-hidden">
              
              <!-- 배경 장식 (은은한 빛 번짐 효과) -->
              <div class="absolute top-0 right-0 -mt-16 -mr-16 w-64 h-64 bg-blue-50 rounded-full blur-3xl opacity-60"></div>
              <div class="absolute bottom-0 left-0 -mb-16 -ml-16 w-64 h-64 bg-indigo-50 rounded-full blur-3xl opacity-60"></div>

              <!-- 콘텐츠 영역 -->
              <div class="relative z-10 flex flex-col gap-8">
                
                <!-- 1. 타이틀 영역 (첫 번째로 등장) -->
                <div class="animate-fade-in-up" style="animation-delay: 100ms;">
                  <div class="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-blue-50/80 text-sm font-medium text-blue-600 mb-6 border border-blue-100">
                    <Sparkles class="w-4 h-4" />
                    <span>Project Introduction</span>
                  </div>
                  <h1 class="text-3xl md:text-[2.5rem] font-bold text-zinc-900 tracking-tight leading-snug">
                    안녕하세요.<br/>
                    <span class="text-blue-600 font-extrabold">
                      Smart AI Engine, Checkine
                    </span>을 기획한 편동혁입니다.
                  </h1>
                </div>

                <!-- 2. 본문 영역 (두 번째로 등장) -->
                <div class="space-y-6 text-[1.1rem] text-zinc-600 leading-relaxed break-keep">
                  <p class="animate-fade-in-up" style="animation-delay: 300ms;">
                    최근 들어 AI의 활용도가 높아지면서 <strong class="text-zinc-800 font-semibold">'AI와 함께 어디까지 만들 수 있나'</strong> 시험해보고 싶어졌고, 기업의 출퇴근 시스템에 조금 더 기여해보고자 하는 마음으로 시도해본 프로젝트입니다.
                  </p>
                  
                  <p class="animate-fade-in-up" style="animation-delay: 500ms;">
                    단순한 출퇴근 시스템을 넘어서 AI를 도입한 시스템이 무엇이 있는지 많은 기능을 기획하고 도입할 예정입니다.<br/>
                    포트폴리오 목적보다는 <strong class="text-zinc-800 font-semibold">연구적인 호기심</strong>에 의해서 만들어진 웹 어플리케이션입니다.
                  </p>
                </div>

                <!-- 3. 마무리 영역 (세 번째로 등장) -->
                <div class="pt-6 mt-2 border-t border-zinc-100 animate-fade-in-up" style="animation-delay: 700ms;">
                  <p class="text-xl text-zinc-800 font-bold tracking-tight">
                    하나하나 많은 기능을 넣어가면서 멋진 웹 어플리케이션을 만들어 보겠습니다.<br/>
                    <span class="text-zinc-500 font-medium text-lg mt-2 block">감사합니다.</span>
                  </p>
                </div>
                
              </div>
            </div>
          </div>

        <!-- Check 메뉴일 때 (출석체크 화면) -->
        <CheckView v-if="activeItem === 'Check'" />

        <!-- Users 메뉴일 때 (예시) -->
        <div v-if="activeItem === 'Users'">
          <h2 class="text-2xl font-bold text-zinc-800">Users Management</h2>
        </div>
        
        <!-- 준비 중인 화면 처리 -->
        <div v-else-if="!['Home', 'Check', 'Users'].includes(activeItem)" class="flex flex-col items-center justify-center h-full text-zinc-400">
          <p>이 메뉴는 아직 준비 중입니다.</p>
        </div>

        <!-- Floating Help Button (?) -->
        <button class="fixed bottom-6 right-6 size-10 flex items-center justify-center rounded-full border border-zinc-200 bg-white shadow-sm hover:bg-zinc-50">
          <HelpCircle class="size-5 text-zinc-500" />
        </button>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { 
  Home, Search, Users, FileText, BarChart3, 
  Mail, Calendar, Bell, Settings, User as UserIcon, HelpCircle, Clock, Sparkles
} from "lucide-vue-next";

// 💡 1. 컴포넌트 불러오기 (경로는 프로젝트 구조에 맞게 수정하세요)
import Sidebar from "./components/layout/Sidebar.vue";
import Header from "./components/layout/Header.vue";
import CheckView from "./Check.vue"; // 새로 만든 Check 화면

const isSidebarOpen = ref(true);
const activeItem = ref("Home");

const navigationItems = [
  { title: "Home", icon: Home },
  { title: "Check", icon: Clock },
  { title: "Users", icon: Users },
  { title: "Documents", icon: FileText },
  { title: "Analytics", icon: BarChart3 },
  { title: "Messages", icon: Mail },
  { title: "Calendar", icon: Calendar },
];

const settingsItems = [
  { title: "Notifications", icon: Bell },
  { title: "Settings", icon: Settings },
  { title: "Profile", icon: UserIcon },
];
</script>

<style scoped>
/* 부드러운 Fade + Slide Up 애니메이션 */
@keyframes fadeInUp {
  0% {
    opacity: 0;
    transform: translateY(24px);
  }
  100% {
    opacity: 1;
    transform: translateY(0);
  }
}

.animate-fade-in-up {
  opacity: 0; /* 초기 상태를 투명하게 설정 */
  animation: fadeInUp 0.8s cubic-bezier(0.16, 1, 0.3, 1) forwards;
}

/* 텍스트 줄바꿈 최적화 (단어가 중간에 잘리지 않게) */
.break-keep {
  word-break: keep-all;
}
</style>