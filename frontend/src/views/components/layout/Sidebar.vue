<template>
  <div class="sidebar-root">
    <div 
      v-if="isOpen" 
      @click="$emit('close')" 
      class="fixed inset-0 z-40 bg-zinc-900/50 dark:bg-black/60 backdrop-blur-sm md:hidden animate-in fade-in duration-300"
    ></div>

    <aside :class="[
      'flex flex-col bg-white dark:bg-zinc-950 border-r border-zinc-200 dark:border-zinc-800 transition-all duration-300 ease-in-out',
      /* PC (md 이상) 설정: 화면을 밀어내며 줄어들기 */
      'md:relative md:translate-x-0 md:shadow-none',
      isOpen ? 'md:w-[260px]' : 'md:w-[70px]',
      /* 모바일 설정: 서랍처럼 튀어나오기 */
      'fixed inset-y-0 left-0 z-50 h-[100dvh] w-[260px]',
      isOpen ? 'translate-x-0 shadow-2xl' : '-translate-x-full'
    ]">
      <div class="flex items-center gap-3 px-4 h-[64px]">
        <div :class="[
          'flex shrink-0 items-center justify-center rounded-lg overflow-hidden transition-all duration-300',
          isOpen ? 'size-10' : 'size-9'
        ]">
          <img src="@/assets/logo-checkine.png" alt="Checkine Logo"
            class="size-full object-cover scale-125 transition-transform duration-300 dark:brightness-90" />
        </div>

        <div v-if="isOpen" class="flex flex-col overflow-hidden animate-in fade-in duration-500">
          <span class="text-sm font-black text-zinc-900 dark:text-zinc-100 leading-tight tracking-tighter">Checkine</span>
          <span class="text-[10px] text-blue-600 font-bold leading-tight uppercase tracking-widest">AI Engine</span>
        </div>
      </div>

      <hr class="border-zinc-200 dark:border-zinc-800" />

      <div class="flex-1 overflow-y-auto pt-4 space-y-6">
        <div class="px-3">
          <p v-if="isOpen"
            class="px-2 mb-2 text-[11px] font-medium text-zinc-500 dark:text-zinc-400 uppercase tracking-tight">
            Navigation
          </p>
          <nav class="space-y-1">
            <button v-for="item in navItems" :key="item.title"
              @click="$emit('update:activeItem', item.title); $emit('close')"
              :class="[
                'w-full flex items-center gap-3 px-3 py-2 rounded-md transition-colors group',
                activeItem === item.title
                  ? 'bg-zinc-100 dark:bg-zinc-800 text-zinc-900 dark:text-white font-medium'
                  : 'text-zinc-600 dark:text-zinc-400 hover:bg-zinc-100 dark:hover:bg-zinc-800 hover:text-zinc-900 dark:hover:text-white'
              ]">
              <component :is="item.icon" class="size-[18px] shrink-0" />
              <span v-if="isOpen" class="text-[14px] flex-1 text-left">{{ item.title }}</span>
              <span v-if="isOpen && item.adminOnly"
                class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-purple-100 dark:bg-purple-900/40 text-purple-600 dark:text-purple-400 shrink-0">
                ADMIN
              </span>
            </button>
          </nav>
        </div>

        <div class="px-3">
          <p v-if="isOpen"
            class="px-2 mb-2 text-[11px] font-medium text-zinc-500 dark:text-zinc-400 uppercase tracking-tight">
            Account
          </p>
          <nav class="space-y-1">
            <button v-for="item in accountItems" :key="item.title" 
              @click="$emit('update:activeItem', item.title); $emit('close')" 
              :class="[
                'w-full flex items-center gap-3 px-3 py-2 rounded-md transition-colors group',
                activeItem === item.title
                  ? 'bg-zinc-100 dark:bg-zinc-800 text-zinc-900 dark:text-white font-medium'
                  : 'text-zinc-600 dark:text-zinc-400 hover:bg-zinc-100 dark:hover:bg-zinc-800 hover:text-zinc-900 dark:hover:text-white'
              ]">
              <component :is="item.icon" class="size-[18px] shrink-0" />
              <span v-if="isOpen" class="text-[14px]">{{ item.title }}</span>
            </button>
          </nav>
        </div>
      </div>

      <hr class="border-zinc-200 dark:border-zinc-800" />

      <div class="p-3">
        <div class="flex items-center gap-3 px-2 py-2">
          <div
            class="flex size-8 shrink-0 items-center justify-center rounded-full bg-zinc-100 dark:bg-zinc-800 text-zinc-600 dark:text-zinc-400 border border-zinc-200 dark:border-zinc-700 overflow-hidden">
            <img v-if="authStore.userPicture" :src="authStore.userPicture" alt="Profile" class="size-full object-cover"
              referrerpolicy="no-referrer" />
            <User v-else class="size-4" />
          </div>
          <div v-if="isOpen" class="flex flex-1 flex-col overflow-hidden text-left">
            <span class="text-sm font-medium text-zinc-900 dark:text-zinc-100 leading-none truncate">{{ authStore.userName }}</span>
            <span class="text-xs text-zinc-500 dark:text-zinc-400 truncate mt-1">{{ authStore.userEmail }}</span>
          </div>
        </div>
      </div>
    </aside>
  </div>
</template>

<script setup>
import { User } from "lucide-vue-next"; // 사용되는 아이콘만 임포트
import { computed } from "vue";
import { useAuthStore } from "@/stores/auth";

// ✅ 수정 1: Props 정의 (배열보다는 가독성을 위해 객체 권장)
defineProps({
  isOpen: Boolean,
  activeItem: String,
  navItems: Array,
  accountItems: Array
});

// ✅ 수정 2: 'close' 이벤트를 명시적으로 선언하여 경고 제거
defineEmits(['update:activeItem', 'close']);

const authStore = useAuthStore();

const userInitial = computed(() => {
  return authStore.userName ? authStore.userName.charAt(0) : 'U';
});
</script>