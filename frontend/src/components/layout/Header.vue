<template>
  <header class="h-16 bg-white border-b border-gray-200 flex items-center px-4 sm:px-6 lg:px-8 gap-4">
    <button @click="$emit('toggleMenu')" class="lg:hidden p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors -ml-2">
      <svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
    </button>

    <h1 class="text-lg font-semibold text-gray-900">{{ pageTitle }}</h1>
    <div class="flex-1" />

    <!-- Language switcher -->
    <div class="relative" ref="langRef">
      <button @click="showLangMenu = !showLangMenu" class="flex items-center gap-1.5 px-2.5 py-1.5 text-sm text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors">
        <svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
        <span class="font-medium">{{ currentLocaleFlag }}</span>
      </button>
      <transition name="dropdown">
        <div v-if="showLangMenu" class="absolute end-0 top-10 w-44 bg-white rounded-xl border border-gray-200 shadow-xl py-1 z-50">
          <button v-for="loc in SUPPORTED_LOCALES" :key="loc.code" @click="switchLocale(loc.code)"
            class="flex items-center gap-3 w-full px-4 py-2 text-sm transition-colors"
            :class="locale === loc.code ? 'bg-brand-50 text-brand-700 font-medium' : 'text-gray-700 hover:bg-gray-50'">
            <span class="text-xs font-bold w-6">{{ loc.flag }}</span>
            {{ loc.label }}
          </button>
        </div>
      </transition>
    </div>

    <!-- User menu -->
    <div class="relative" ref="menuRef">
      <button @click="showUserMenu = !showUserMenu" class="flex items-center gap-2 p-1.5 rounded-xl hover:bg-gray-100 transition-colors">
        <div class="w-8 h-8 bg-brand-100 text-brand-700 rounded-lg flex items-center justify-center text-sm font-bold">
          {{ userInitial }}
        </div>
        <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-gray-400 hidden sm:block"><polyline points="6 9 12 15 18 9"/></svg>
      </button>
      <transition name="dropdown">
        <div v-if="showUserMenu" class="absolute end-0 top-12 w-56 bg-white rounded-xl border border-gray-200 shadow-xl py-1 z-50">
          <div class="px-4 py-3 border-b border-gray-100">
            <div class="text-sm font-medium text-gray-900 truncate">{{ displayName }}</div>
            <div class="text-xs text-gray-500 truncate">{{ user }}</div>
          </div>
          <div class="border-t border-gray-100 pt-1">
            <button @click="handleLogout" class="flex items-center gap-2 w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50 transition-colors">
              <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" class="text-red-400"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
              {{ t('nav.sign_out') }}
            </button>
          </div>
        </div>
      </transition>
    </div>
  </header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useI18n } from "vue-i18n";
import { useAuth } from "@/composables/useAuth";
import { setLocale, SUPPORTED_LOCALES } from "@/i18n";

defineEmits(["toggleMenu"]);

const route = useRoute();
const router = useRouter();
const { t, locale } = useI18n();
const { user, client, fullName, logout } = useAuth();

const showUserMenu = ref(false);
const showLangMenu = ref(false);
const menuRef = ref(null);
const langRef = ref(null);

const currentLocaleFlag = computed(() => {
  const loc = SUPPORTED_LOCALES.find((l) => l.code === locale.value);
  return loc ? loc.flag : "EN";
});

function switchLocale(code) {
  setLocale(code);
  showLangMenu.value = false;
}

const pageTitleKeys = {
  ClientDashboard: "nav.dashboard",
  ClientRequests: "nav.requests",
  ClientRequestDetail: "nav.request_detail",
  ClientQuotations: "nav.quotations",
  ClientQuotationDetail: "nav.quotation_detail",
  ClientInvoices: "nav.invoices",
  ClientInvoiceDetail: "nav.invoice_detail",
  ClientShipments: "nav.shipments",
  ClientShipmentDetail: "nav.shipment_detail",
  ClientSettings: "nav.settings",
  AdminDashboard: "admin.dashboard_title",
  AdminClients: "admin.clients_title",
  AdminClientDetail: "admin.client_detail_title",
  AdminRequests: "admin.requests_title",
  AdminRequestDetail: "nav.request_detail",
  AdminQuotations: "admin.quotations_title",
  AdminQuotationDetail: "nav.quotation_detail",
  AdminInvoices: "admin.invoices_title",
  AdminInvoiceDetail: "nav.invoice_detail",
  AdminShipments: "admin.shipments_title",
  AdminShipmentDetail: "nav.shipment_detail",
};

const pageTitle = computed(() => {
  const key = pageTitleKeys[route.name];
  return key ? t(key) : t("nav.portal");
});

const displayName = computed(() => {
  return fullName.value || client.value?.customer_name || "User";
});

const userInitial = computed(() => {
  return (displayName.value || "U").charAt(0).toUpperCase();
});

async function handleLogout() {
  await logout();
  router.push("/maslak/login");
}

function handleClickOutside(event) {
  if (menuRef.value && !menuRef.value.contains(event.target)) showUserMenu.value = false;
  if (langRef.value && !langRef.value.contains(event.target)) showLangMenu.value = false;
}

onMounted(() => document.addEventListener("click", handleClickOutside));
onUnmounted(() => document.removeEventListener("click", handleClickOutside));
</script>

<style scoped>
.dropdown-enter-active { transition: all 0.15s ease-out; }
.dropdown-leave-active { transition: all 0.1s ease-in; }
.dropdown-enter-from { opacity: 0; transform: translateY(-4px) scale(0.97); }
.dropdown-leave-to { opacity: 0; transform: translateY(-2px) scale(0.98); }
</style>
