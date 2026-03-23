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
      <!-- Request Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between">
          <div>
            <div class="flex items-center gap-3">
              <h2 class="text-2xl font-bold text-gray-900">{{ detail.name }}</h2>
              <StatusBadge :status="detail.status" />
              <StatusBadge :status="detail.priority" />
            </div>
            <p class="text-gray-500 mt-1">{{ detail.client_name }} &middot; {{ formatDate(detail.request_date) }}</p>
          </div>
        </div>

        <!-- Status Transition Buttons -->
        <div class="flex items-center gap-2 mt-4 pt-4 border-t border-gray-100">
          <span class="text-sm text-gray-500 mr-2">{{ t('requests.update_status') }}:</span>
          <button v-for="action in availableActions" :key="action.status" @click="onUpdateStatus(action.status)"
            :disabled="updateStatus.loading"
            class="px-3 py-1.5 text-xs font-medium rounded-lg transition-colors"
            :class="action.class">
            {{ action.label }}
          </button>
        </div>
      </div>

      <!-- Request Details -->
      <div class="grid lg:grid-cols-3 gap-6 mb-6">
        <div class="card lg:col-span-2">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('requests.details') }}</h3>
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="label">{{ t('requests.client') }}</label>
              <p class="text-sm text-gray-900">{{ detail.client_name }}</p>
            </div>
            <div>
              <label class="label">{{ t('requests.request_date') }}</label>
              <p class="text-sm text-gray-900">{{ formatDate(detail.request_date) }}</p>
            </div>
            <div>
              <label class="label">{{ t('requests.sourcing_market') }}</label>
              <p class="text-sm text-gray-900">{{ detail.sourcing_market || '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('requests.priority') }}</label>
              <StatusBadge :status="detail.priority" />
            </div>
          </div>
          <div v-if="detail.notes" class="mt-4 pt-4 border-t border-gray-100">
            <label class="label">{{ t('requests.notes') }}</label>
            <p class="text-sm text-gray-700 whitespace-pre-wrap">{{ detail.notes }}</p>
          </div>
        </div>

        <!-- Edit Panel -->
        <div class="card">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('common.edit') }}</h3>
          <div class="space-y-3">
            <div>
              <label class="label">{{ t('requests.priority') }}</label>
              <select v-model="editForm.priority" class="input-field text-sm">
                <option value="Normal">Normal</option>
                <option value="Urgent">Urgent</option>
                <option value="Critical">Critical</option>
              </select>
            </div>
            <div>
              <label class="label">{{ t('requests.sourcing_market') }}</label>
              <input v-model="editForm.sourcing_market" type="text" class="input-field text-sm" />
            </div>
            <div>
              <label class="label">{{ t('requests.notes') }}</label>
              <textarea v-model="editForm.notes" rows="3" class="input-field text-sm" />
            </div>
            <button @click="onSaveEdit" class="btn-primary w-full text-sm">{{ t('common.save') }}</button>
          </div>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('requests.items') }}</h3>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('requests.item_name') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('requests.specifications') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('requests.qty') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('requests.target_price') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-if="!detail.items?.length">
                <td colspan="5" class="px-4 py-8 text-center text-sm text-gray-400">{{ t('common.no_data') }}</td>
              </tr>
              <tr v-else v-for="(item, idx) in detail.items" :key="idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900">{{ item.item_name }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ item.specifications || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.qty }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.target_price ? formatCurrency(item.target_price) : '-' }}</td>
              </tr>
            </tbody>
          </table>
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
import { useRequests } from "@/composables/useRequests";
import { formatDate, formatCurrency } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const router = useRouter();
const { requestDetail, updateStatus } = useRequests();

const editForm = reactive({
  priority: "Normal",
  sourcing_market: "",
  notes: "",
});

onMounted(() => {
  requestDetail.fetch({ params: { name: props.name } });
});

const loading = computed(() => requestDetail.loading);
const detail = computed(() => requestDetail.data);

watch(detail, (val) => {
  if (val) {
    editForm.priority = val.priority || "Normal";
    editForm.sourcing_market = val.sourcing_market || "";
    editForm.notes = val.notes || "";
  }
});

const statusFlow = {
  Draft: [{ status: "Sourcing", label: "Start Sourcing", class: "bg-blue-100 text-blue-700 hover:bg-blue-200" }],
  Sourcing: [{ status: "Quoted", label: "Mark Quoted", class: "bg-purple-100 text-purple-700 hover:bg-purple-200" }],
  Quoted: [
    { status: "Approved", label: "Approve", class: "bg-green-100 text-green-700 hover:bg-green-200" },
    { status: "Cancelled", label: "Cancel", class: "bg-red-100 text-red-700 hover:bg-red-200" },
  ],
  Approved: [{ status: "Ordered", label: "Mark Ordered", class: "bg-indigo-100 text-indigo-700 hover:bg-indigo-200" }],
  Ordered: [{ status: "Closed", label: "Close", class: "bg-gray-200 text-gray-700 hover:bg-gray-300" }],
};

const availableActions = computed(() => {
  return statusFlow[detail.value?.status] || [];
});

async function onUpdateStatus(newStatus) {
  await updateStatus.fetch({
    params: { name: props.name, status: newStatus },
  });
  requestDetail.fetch({ params: { name: props.name } });
}

async function onSaveEdit() {
  await updateStatus.fetch({
    params: { name: props.name, ...editForm },
  });
  requestDetail.fetch({ params: { name: props.name } });
}
</script>
