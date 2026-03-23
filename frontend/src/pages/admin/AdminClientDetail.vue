<template>
  <div class="animate-fade-in">
    <!-- Back Button -->
    <button @click="router.back()" class="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-4 transition-colors">
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" /></svg>
      {{ t('common.back') }}
    </button>

    <!-- Loading Skeleton -->
    <div v-if="loading" class="space-y-6">
      <div class="card"><div class="skeleton h-8 w-64 mb-4" /><div class="skeleton h-4 w-48" /></div>
      <div class="card"><div class="skeleton h-40 w-full" /></div>
    </div>

    <template v-else-if="detail">
      <!-- Client Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between">
          <div>
            <h2 class="text-2xl font-bold text-gray-900">{{ detail.customer_name }}</h2>
            <p class="text-gray-500 mt-1">{{ detail.name }}</p>
          </div>
          <div class="flex items-center gap-2">
            <span v-if="detail.portal_access" class="inline-flex items-center gap-1 text-xs font-medium text-green-700 bg-green-50 px-2.5 py-1 rounded-full">
              <span class="w-1.5 h-1.5 rounded-full bg-green-500" />
              Portal Active
            </span>
            <button v-if="!detail.portal_access" @click="onSetupPortal" :disabled="setupPortalAccess.loading"
              class="btn-primary text-sm">
              {{ setupPortalAccess.loading ? t('common.loading') : t('clients.setup_portal') }}
            </button>
          </div>
        </div>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
        <div v-for="stat in stats" :key="stat.key" class="card text-center">
          <div class="text-xs font-medium text-gray-500 uppercase tracking-wide">{{ stat.label }}</div>
          <div class="text-xl font-bold mt-1" :class="stat.color">{{ stat.value }}</div>
        </div>
      </div>

      <!-- Edit Form -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('clients.maslak_fields') }}</h3>
        <div class="grid md:grid-cols-2 gap-4">
          <div>
            <label class="label">{{ t('clients.client_type') }}</label>
            <select v-model="form.client_type" class="input-field">
              <option value="">-- Select --</option>
              <option value="Buyer">Buyer</option>
              <option value="Importer">Importer</option>
              <option value="Wholesaler">Wholesaler</option>
              <option value="Retailer">Retailer</option>
            </select>
          </div>
          <div>
            <label class="label">{{ t('clients.sourcing_markets') }}</label>
            <input v-model="form.sourcing_markets" type="text" class="input-field" placeholder="e.g. China, Turkey" />
          </div>
          <div>
            <label class="label">{{ t('clients.commission_model') }}</label>
            <select v-model="form.commission_model" class="input-field">
              <option value="">-- Select --</option>
              <option value="Percentage">Percentage</option>
              <option value="Fixed">Fixed</option>
              <option value="Tiered">Tiered</option>
            </select>
          </div>
          <div>
            <label class="label">{{ t('clients.commission_rate') }}</label>
            <input v-model="form.commission_rate" type="number" step="0.01" class="input-field" placeholder="e.g. 5.00" />
          </div>
          <div>
            <label class="label">{{ t('clients.account_manager') }}</label>
            <input v-model="form.account_manager" type="text" class="input-field" placeholder="Account manager name" />
          </div>
          <div class="flex items-end">
            <label class="flex items-center gap-2 cursor-pointer">
              <input v-model="form.portal_access" type="checkbox" class="rounded border-gray-300 text-brand-600 focus:ring-brand-500" />
              <span class="text-sm text-gray-700">{{ t('clients.portal_access') }}</span>
            </label>
          </div>
        </div>
        <div class="flex justify-end mt-6">
          <button @click="onSave" :disabled="updateClient.loading" class="btn-primary">
            {{ updateClient.loading ? t('common.saving') : t('common.save') }}
          </button>
        </div>
      </div>
    </template>

    <div v-else class="card text-center py-12 text-gray-400">{{ t('common.not_found') }}</div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useClients } from "@/composables/useClients";
import { formatCurrency } from "@/utils/helpers";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const router = useRouter();
const { clientDetail, updateClient, setupPortalAccess } = useClients();

const form = reactive({
  client_type: "",
  sourcing_markets: "",
  commission_model: "",
  commission_rate: "",
  account_manager: "",
  portal_access: false,
});

onMounted(() => {
  clientDetail.fetch({ params: { name: props.name } });
});

const loading = computed(() => clientDetail.loading);
const detail = computed(() => clientDetail.data);

watch(detail, (val) => {
  if (val) {
    form.client_type = val.client_type || "";
    form.sourcing_markets = val.sourcing_markets || "";
    form.commission_model = val.commission_model || "";
    form.commission_rate = val.commission_rate || "";
    form.account_manager = val.account_manager || "";
    form.portal_access = !!val.portal_access;
  }
});

const stats = computed(() => {
  const s = detail.value?.stats || {};
  return [
    { key: "requests", label: t('dashboard.total_requests'), value: s.total_requests || 0, color: "text-gray-900" },
    { key: "quotations", label: t('dashboard.total_quotations'), value: s.total_quotations || 0, color: "text-blue-600" },
    { key: "invoices", label: t('invoices.title'), value: s.total_invoices || 0, color: "text-purple-600" },
    { key: "shipments", label: t('shipments.title'), value: s.total_shipments || 0, color: "text-indigo-600" },
    { key: "revenue", label: t('dashboard.total_revenue'), value: formatCurrency(s.total_revenue), color: "text-green-600" },
  ];
});

async function onSave() {
  await updateClient.fetch({
    params: {
      name: props.name,
      ...form,
    },
  });
  clientDetail.fetch({ params: { name: props.name } });
}

async function onSetupPortal() {
  await setupPortalAccess.fetch({ params: { name: props.name } });
  clientDetail.fetch({ params: { name: props.name } });
}
</script>
