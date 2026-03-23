<template>
  <aside class="w-64 bg-white flex flex-col" :class="locale === 'ar' ? 'border-l border-gray-200' : 'border-r border-gray-200'">
    <!-- Logo -->
    <div class="h-16 flex items-center px-5 border-b border-gray-100">
      <router-link to="/maslak/dashboard" class="flex items-center gap-2.5 group">
        <div class="w-8 h-8 bg-brand-600 rounded-lg flex items-center justify-center">
          <span class="text-white font-bold text-sm">M</span>
        </div>
        <span class="text-base font-bold text-gray-900 group-hover:text-brand-700 transition-colors">Maslak</span>
      </router-link>
      <button @click="$emit('close')" class="lg:hidden p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors" :class="locale === 'ar' ? 'mr-auto' : 'ml-auto'">
        <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
      </button>
    </div>

    <!-- Navigation -->
    <nav class="flex-1 px-3 py-4 space-y-0.5 overflow-y-auto">
      <router-link v-for="item in navItems" :key="item.name" :to="item.to"
        class="flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150"
        :class="isActive(item.to) ? 'bg-brand-50 text-brand-700 shadow-sm' : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'"
        @click="$emit('close')">
        <component :is="item.iconComponent" class="w-5 h-5 flex-shrink-0" />
        {{ t(`nav.${item.name}`) }}
      </router-link>
    </nav>

    <!-- Client info -->
    <div class="p-4 border-t border-gray-100">
      <div class="flex items-center gap-3">
        <div class="w-9 h-9 bg-brand-100 text-brand-700 rounded-xl flex items-center justify-center text-sm font-bold flex-shrink-0">
          {{ clientInitial }}
        </div>
        <div class="min-w-0">
          <div class="text-sm font-medium text-gray-900 truncate">{{ client?.customer_name || 'Client' }}</div>
          <div class="text-xs text-brand-600 truncate">{{ client?.client_type || 'Client' }}</div>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { h, computed } from "vue";
import { useRoute } from "vue-router";
import { useI18n } from "vue-i18n";
import { useAuth } from "@/composables/useAuth";

defineEmits(["close"]);

const route = useRoute();
const { t, locale } = useI18n();
const { client } = useAuth();

const clientInitial = computed(() => {
  return (client.value?.customer_name || "C").charAt(0).toUpperCase();
});

function isActive(to) {
  return route.path === to || route.path.startsWith(to + "/");
}

function svgIcon(paths) {
  return {
    render: () => h('svg', {
      xmlns: 'http://www.w3.org/2000/svg', width: 20, height: 20, viewBox: '0 0 24 24',
      fill: 'none', stroke: 'currentColor', 'stroke-width': 2,
      'stroke-linecap': 'round', 'stroke-linejoin': 'round',
    }, paths.map(([tag, a]) => h(tag, a))),
  };
}

const navItems = [
  { to: "/maslak/dashboard", name: "dashboard", iconComponent: svgIcon([['rect', { x: 3, y: 3, width: 7, height: 7 }], ['rect', { x: 14, y: 3, width: 7, height: 7 }], ['rect', { x: 14, y: 14, width: 7, height: 7 }], ['rect', { x: 3, y: 14, width: 7, height: 7 }]]) },
  { to: "/maslak/requests", name: "requests", iconComponent: svgIcon([['path', { d: 'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z' }], ['polyline', { points: '14 2 14 8 20 8' }], ['line', { x1: 16, y1: 13, x2: 8, y2: 13 }], ['line', { x1: 16, y1: 17, x2: 8, y2: 17 }]]) },
  { to: "/maslak/quotations", name: "quotations", iconComponent: svgIcon([['line', { x1: 12, y1: 1, x2: 12, y2: 23 }], ['path', { d: 'M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6' }]]) },
  { to: "/maslak/invoices", name: "invoices", iconComponent: svgIcon([['rect', { x: 2, y: 3, width: 20, height: 14, rx: 2, ry: 2 }], ['line', { x1: 8, y1: 21, x2: 16, y2: 21 }], ['line', { x1: 12, y1: 17, x2: 12, y2: 21 }]]) },
  { to: "/maslak/shipments", name: "shipments", iconComponent: svgIcon([['rect', { x: 1, y: 3, width: 15, height: 13 }], ['polygon', { points: '16 8 20 8 23 11 23 16 16 16 16 8' }], ['circle', { cx: 5.5, cy: 18.5, r: 2.5 }], ['circle', { cx: 18.5, cy: 18.5, r: 2.5 }]]) },
  { to: "/maslak/settings", name: "settings", iconComponent: svgIcon([['circle', { cx: 12, cy: 12, r: 3 }], ['path', { d: 'M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09' }]]) },
];
</script>
