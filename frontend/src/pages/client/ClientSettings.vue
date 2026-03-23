<template>
  <div class="animate-fade-in">
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ t('settings.title') }}</h2>
      <p class="text-gray-500 mt-1">{{ t('settings.subtitle') }}</p>
    </div>

    <!-- Loading skeleton -->
    <div v-if="loading" class="space-y-6">
      <div class="card">
        <div class="skeleton h-6 w-48 mb-6" />
        <div class="grid grid-cols-2 gap-4">
          <div v-for="i in 6" :key="i">
            <div class="skeleton h-4 w-24 mb-2" />
            <div class="skeleton h-5 w-40" />
          </div>
        </div>
      </div>
    </div>

    <template v-else-if="clientData">
      <!-- Client Profile -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-6">{{ t('settings.client_profile') }}</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.client_name') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.customer_name || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.client_type') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.customer_type || clientData.client_type || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.client_id') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.name || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.account_manager') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.account_manager_name || clientData.account_manager || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.email') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.email || clientData.email_id || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.phone') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.phone || clientData.mobile_no || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.country') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.country || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.currency') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ clientData.default_currency || clientData.currency || '-' }}</div>
          </div>
        </div>
      </div>

      <!-- Sourcing Markets -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('settings.sourcing_markets') }}</h3>
        <div v-if="markets.length" class="flex flex-wrap gap-2">
          <span v-for="market in markets" :key="market"
            class="inline-flex items-center px-3 py-1.5 rounded-full text-sm font-medium bg-brand-50 text-brand-700">
            {{ market }}
          </span>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('settings.no_sourcing_markets') }}</div>
      </div>

      <!-- Portal User Info -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-6">{{ t('settings.portal_access') }}</h3>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.portal_user') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ user || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('settings.full_name') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ fullName || '-' }}</div>
          </div>
        </div>
      </div>
    </template>

    <!-- Not found -->
    <div v-else class="card text-center py-12">
      <p class="text-gray-400">{{ t('settings.no_client_data') }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useAuth } from "@/composables/useAuth";
import { useClients } from "@/composables/useClients";

const { t } = useI18n();
const { client, user, fullName } = useAuth();
const { clientDetail } = useClients();

onMounted(() => {
  if (client.value?.name) {
    clientDetail.fetch({ params: { name: client.value.name } });
  }
});

const loading = computed(() => clientDetail.loading);
const clientData = computed(() => clientDetail.data || client.value);

const markets = computed(() => {
  const data = clientData.value;
  if (!data) return [];
  if (Array.isArray(data.sourcing_markets)) {
    return data.sourcing_markets.map((m) => m.market || m.sourcing_market || m);
  }
  if (data.sourcing_market) return [data.sourcing_market];
  return [];
});
</script>
