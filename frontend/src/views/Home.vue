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
        <!-- Main Content Card -->
        <div class="rounded-xl border border-zinc-200 p-8">
          <h2 class="text-xl font-bold text-zinc-900 mb-2">{{ activeItem }} Content</h2>
          <p class="text-zinc-500 text-[15px] leading-relaxed max-w-3xl">
            This is the main content area for {{ activeItem }}. The sidebar can be toggled using
            the menu button in the header or by pressing Cmd/Ctrl + B.
          </p>
        </div>

        <!-- Three Cards Grid -->
        <div class="grid gap-4 md:grid-cols-3">
          <div v-for="i in 3" :key="i" class="rounded-xl border border-zinc-200 p-6">
            <h3 class="font-bold text-zinc-900 mb-2">Card {{ i }}</h3>
            <p class="text-sm text-zinc-500 leading-normal">
              {{ 
                [
                  "Sample content demonstrating the layout.",
                  "The sidebar is fully responsive and works on mobile devices.",
                  "Click any navigation item to see it highlighted."
                ][i-1] 
              }}
            </p>
          </div>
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
  Mail, Calendar, Bell, Settings, User, HelpCircle 
} from "lucide-vue-next";
import Sidebar from "./components/layout/Sidebar.vue";
import Header from "./components/layout/Header.vue";

const isSidebarOpen = ref(true);
const activeItem = ref("Home");

const navigationItems = [
  { title: "Home", icon: Home },
  { title: "Search", icon: Search },
  { title: "Users", icon: Users },
  { title: "Documents", icon: FileText },
  { title: "Analytics", icon: BarChart3 },
  { title: "Messages", icon: Mail },
  { title: "Calendar", icon: Calendar },
];

const settingsItems = [
  { title: "Notifications", icon: Bell },
  { title: "Settings", icon: Settings },
  { title: "Profile", icon: User },
];
</script>