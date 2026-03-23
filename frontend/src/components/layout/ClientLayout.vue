<template>
  <div class="min-h-screen bg-gray-50 flex" :class="{ 'flex-row-reverse': isRTL }">
    <!-- Sidebar (desktop) -->
    <ClientSidebar class="hidden lg:flex" />

    <!-- Mobile overlay -->
    <transition name="overlay">
      <div v-if="mobileMenuOpen" class="fixed inset-0 bg-black/40 backdrop-blur-sm z-40 lg:hidden" @click="mobileMenuOpen = false" />
    </transition>

    <!-- Mobile sidebar -->
    <transition name="slide">
      <ClientSidebar v-if="mobileMenuOpen" class="fixed inset-y-0 z-50 lg:hidden shadow-2xl" :class="isRTL ? 'right-0' : 'left-0'" @close="mobileMenuOpen = false" />
    </transition>

    <!-- Main content -->
    <div class="flex-1 flex flex-col min-w-0">
      <Header @toggle-menu="mobileMenuOpen = !mobileMenuOpen" />
      <main class="flex-1 p-4 sm:p-6 lg:p-8 overflow-auto">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from "vue";
import { useI18n } from "vue-i18n";
import ClientSidebar from "./ClientSidebar.vue";
import Header from "./Header.vue";

const { locale } = useI18n();
const mobileMenuOpen = ref(false);
const isRTL = computed(() => locale.value === "ar");
</script>

<style scoped>
.slide-enter-active, .slide-leave-active { transition: transform 0.25s ease; }
.slide-enter-from, .slide-leave-to { transform: translateX(-100%); }
[dir="rtl"] .slide-enter-from, [dir="rtl"] .slide-leave-to { transform: translateX(100%); }
.overlay-enter-active, .overlay-leave-active { transition: opacity 0.25s ease; }
.overlay-enter-from, .overlay-leave-to { opacity: 0; }
.page-enter-active { transition: all 0.2s ease-out; }
.page-leave-active { transition: all 0.15s ease-in; }
.page-enter-from { opacity: 0; transform: translateY(8px); }
.page-leave-to { opacity: 0; }
</style>
