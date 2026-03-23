<template>
  <div class="animate-fade-in">
    <!-- Back Button -->
    <button @click="router.back()" class="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-4 transition-colors">
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" /></svg>
      {{ t('common.back') }}
    </button>

    <!-- Loading -->
    <div v-if="loading" class="space-y-6">
      <div class="card"><div class="skeleton h-8 w-64 mb-4" /><div class="skeleton h-4 w-48" /></div>
      <div class="card"><div class="skeleton h-60 w-full" /></div>
    </div>

    <template v-else-if="detail">
      <!-- Shipment Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between">
          <div>
            <div class="flex items-center gap-3">
              <h2 class="text-2xl font-bold text-gray-900">{{ detail.name }}</h2>
              <StatusBadge :status="detail.status" />
            </div>
            <p class="text-gray-500 mt-1">{{ detail.client_name }}</p>
          </div>
          <div class="text-right">
            <div class="text-sm text-gray-500">{{ t('shipments.eta') }}</div>
            <div class="text-lg font-semibold text-gray-900">{{ detail.eta ? formatDate(detail.eta) : 'TBD' }}</div>
          </div>
        </div>

        <!-- Status Update Buttons -->
        <div class="flex items-center gap-2 mt-4 pt-4 border-t border-gray-100">
          <span class="text-sm text-gray-500 mr-2">{{ t('shipments.update_status') }}:</span>
          <button v-for="action in availableActions" :key="action.status" @click="onUpdateStatus(action.status)"
            :disabled="updateStatus.loading"
            class="px-3 py-1.5 text-xs font-medium rounded-lg transition-colors"
            :class="action.class">
            {{ action.label }}
          </button>
        </div>
      </div>

      <!-- Info Grid -->
      <div class="grid lg:grid-cols-3 gap-6 mb-6">
        <!-- Tracking Info -->
        <div class="card lg:col-span-2">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.tracking_info') }}</h3>
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="label">{{ t('shipments.shipping_method') }}</label>
              <p class="text-sm text-gray-900">{{ detail.shipping_method || '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('shipments.tracking_number') }}</label>
              <p class="text-sm text-gray-900 font-mono">{{ detail.tracking_number || '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('shipments.origin') }}</label>
              <p class="text-sm text-gray-900">{{ detail.origin || '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('shipments.destination') }}</label>
              <p class="text-sm text-gray-900">{{ detail.destination || '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('shipments.ship_date') }}</label>
              <p class="text-sm text-gray-900">{{ detail.ship_date ? formatDate(detail.ship_date) : '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('shipments.eta') }}</label>
              <p class="text-sm text-gray-900">{{ detail.eta ? formatDate(detail.eta) : 'TBD' }}</p>
            </div>
          </div>
        </div>

        <!-- Documents -->
        <div class="card">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.documents') }}</h3>
          <div v-if="detail.documents?.length" class="space-y-2">
            <a v-for="doc in detail.documents" :key="doc.name" :href="doc.file_url" target="_blank"
              class="flex items-center gap-2 p-2 rounded-lg hover:bg-gray-50 transition-colors text-sm">
              <svg class="w-4 h-4 text-gray-400 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" /></svg>
              <span class="text-brand-600 hover:underline truncate">{{ doc.file_name || doc.name }}</span>
            </a>
          </div>
          <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('shipments.no_documents') }}</div>
        </div>
      </div>

      <!-- Cargo Items -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.cargo') }}</h3>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('shipments.item_name') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('shipments.qty') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('shipments.weight') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('shipments.description') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-if="!detail.cargo?.length">
                <td colspan="5" class="px-4 py-8 text-center text-sm text-gray-400">{{ t('common.no_data') }}</td>
              </tr>
              <tr v-else v-for="(item, idx) in detail.cargo" :key="idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900">{{ item.item_name }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.qty }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.weight || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ item.description || '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Status Timeline -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.status_timeline') }}</h3>
        <div v-if="detail.status_log?.length" class="relative">
          <div class="absolute left-4 top-0 bottom-0 w-0.5 bg-gray-200" />
          <div v-for="(log, idx) in detail.status_log" :key="idx" class="relative flex gap-4 pb-6 last:pb-0">
            <div class="relative z-10 flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center"
              :class="idx === 0 ? 'bg-brand-600 text-white' : 'bg-gray-200 text-gray-500'">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
            </div>
            <div class="pt-0.5">
              <div class="text-sm font-medium text-gray-900">{{ log.status }}</div>
              <div class="text-xs text-gray-500">{{ formatDate(log.timestamp || log.creation) }}</div>
              <div v-if="log.note" class="text-sm text-gray-600 mt-1">{{ log.note }}</div>
            </div>
          </div>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('shipments.no_status_logs') }}</div>
      </div>

      <!-- Add Status Log Entry -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.add_status_log') }}</h3>
        <div class="grid md:grid-cols-2 gap-4">
          <div>
            <label class="label">{{ t('shipments.status') }}</label>
            <select v-model="logForm.status" class="input-field">
              <option value="">-- Select --</option>
              <option v-for="s in allStatuses" :key="s" :value="s">{{ s }}</option>
            </select>
          </div>
          <div>
            <label class="label">{{ t('shipments.location') }}</label>
            <input v-model="logForm.location" type="text" class="input-field" :placeholder="t('shipments.location_placeholder')" />
          </div>
        </div>
        <div class="mt-3">
          <label class="label">{{ t('shipments.note') }}</label>
          <textarea v-model="logForm.note" rows="2" class="input-field" :placeholder="t('shipments.note_placeholder')" />
        </div>
        <div class="flex justify-end mt-4">
          <button @click="onAddLog" :disabled="updateTracking.loading || !logForm.status" class="btn-primary">
            {{ updateTracking.loading ? t('common.loading') : t('shipments.add_entry') }}
          </button>
        </div>
      </div>
    </template>

    <div v-else class="card text-center py-12 text-gray-400">{{ t('common.not_found') }}</div>
  </div>
</template>

<script setup>
import { reactive, computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useShipments } from "@/composables/useShipments";
import { formatDate } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const router = useRouter();
const { shipmentDetail, updateStatus, updateTracking } = useShipments();

const logForm = reactive({
  status: "",
  location: "",
  note: "",
});

const allStatuses = [
  "Preparing", "Quality Check", "At Warehouse", "Customs Clearance",
  "In Transit", "Arrived at Port", "Last Mile", "Delivered",
];

onMounted(() => {
  shipmentDetail.fetch({ params: { name: props.name } });
});

const loading = computed(() => shipmentDetail.loading);
const detail = computed(() => shipmentDetail.data);

const statusFlow = {
  Preparing: [{ status: "Quality Check", label: "Quality Check", class: "bg-yellow-100 text-yellow-700 hover:bg-yellow-200" }],
  "Quality Check": [{ status: "At Warehouse", label: "Move to Warehouse", class: "bg-blue-100 text-blue-700 hover:bg-blue-200" }],
  "At Warehouse": [{ status: "Customs Clearance", label: "Customs", class: "bg-orange-100 text-orange-700 hover:bg-orange-200" }],
  "Customs Clearance": [{ status: "In Transit", label: "Ship", class: "bg-purple-100 text-purple-700 hover:bg-purple-200" }],
  "In Transit": [{ status: "Arrived at Port", label: "Arrived at Port", class: "bg-indigo-100 text-indigo-700 hover:bg-indigo-200" }],
  "Arrived at Port": [{ status: "Last Mile", label: "Last Mile", class: "bg-cyan-100 text-cyan-700 hover:bg-cyan-200" }],
  "Last Mile": [{ status: "Delivered", label: "Mark Delivered", class: "bg-green-100 text-green-700 hover:bg-green-200" }],
};

const availableActions = computed(() => {
  return statusFlow[detail.value?.status] || [];
});

async function onUpdateStatus(newStatus) {
  await updateStatus.fetch({
    params: { name: props.name, status: newStatus },
  });
  shipmentDetail.fetch({ params: { name: props.name } });
}

async function onAddLog() {
  await updateTracking.fetch({
    params: {
      name: props.name,
      ...logForm,
    },
  });
  logForm.status = "";
  logForm.location = "";
  logForm.note = "";
  shipmentDetail.fetch({ params: { name: props.name } });
}
</script>
