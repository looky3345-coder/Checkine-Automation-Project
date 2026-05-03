<template>
  <!-- 💡 추가: 모바일에서 메뉴가 열렸을 때 뒷배경 어둡게 처리 (클릭 시 닫힘) -->
  <div v-if="isOpen" @click="$emit('close')" 
    class="fixed inset-0 z-40 bg-zinc-900/50 dark:bg-black/60 backdrop-blur-sm md:hidden animate-in fade-in duration-300">
  </div>

  <!-- 💡 수정 1: 모바일은 fixed(공중 부양), PC는 relative(밀어내기) 방식으로 반응형 클래스 적용 -->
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
          <!-- 💡 수정 2: 메뉴 클릭 시 업데이트와 동시에 모바일 서랍을 닫기 위해 $emit('close') 추가 -->
          <button v-for="item in navItems" :key="item.title" 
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
</template>

<script setup>
import { Home, User, Building, Sparkles } from "lucide-vue-next";
import { computed } from "vue";
import { useAuthStore } from "@/stores/auth";
defineProps(['isOpen', 'activeItem', 'navItems', 'accountItems']);
defineEmits(['update:activeItem']);

const authStore = useAuthStore();

const userInitial = computed(() => {
  return authStore.userName ? authStore.userName.charAt(0) : 'U';
});

</script>