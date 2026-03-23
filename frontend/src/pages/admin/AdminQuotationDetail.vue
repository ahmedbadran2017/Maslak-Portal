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
      <!-- Quotation Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between">
          <div>
            <div class="flex items-center gap-3">
              <h2 class="text-2xl font-bold text-gray-900">{{ detail.name }}</h2>
              <StatusBadge :status="detail.status" />
            </div>
            <p class="text-gray-500 mt-1">
              {{ detail.client_name }}
              <span v-if="detail.sourcing_request"> &middot; {{ detail.sourcing_request }}</span>
            </p>
          </div>
          <div class="text-right">
            <div class="text-sm text-gray-500">{{ t('quotations.grand_total') }}</div>
            <div class="text-2xl font-bold text-gray-900">{{ formatCurrency(detail.grand_total) }}</div>
          </div>
        </div>

        <!-- Status Actions -->
        <div class="flex items-center gap-2 mt-4 pt-4 border-t border-gray-100">
          <span class="text-sm text-gray-500 mr-2">{{ t('quotations.actions') }}:</span>
          <button v-for="action in availableActions" :key="action.status" @click="onUpdateStatus(action.status)"
            :disabled="updateStatus.loading"
            class="px-3 py-1.5 text-xs font-medium rounded-lg transition-colors"
            :class="action.class">
            {{ action.label }}
          </button>
        </div>
      </div>

      <!-- Quotation Info -->
      <div class="grid lg:grid-cols-3 gap-6 mb-6">
        <div class="card lg:col-span-2">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('quotations.details') }}</h3>
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="label">{{ t('quotations.client') }}</label>
              <p class="text-sm text-gray-900">{{ detail.client_name }}</p>
            </div>
            <div>
              <label class="label">{{ t('quotations.sourcing_request') }}</label>
              <router-link v-if="detail.sourcing_request" :to="`/maslak/admin/requests/${detail.sourcing_request}`"
                class="text-sm text-brand-600 hover:underline">{{ detail.sourcing_request }}</router-link>
              <p v-else class="text-sm text-gray-400">-</p>
            </div>
            <div>
              <label class="label">{{ t('quotations.validity_date') }}</label>
              <p class="text-sm text-gray-900">{{ detail.validity_date ? formatDate(detail.validity_date) : '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('quotations.currency') }}</label>
              <p class="text-sm text-gray-900">{{ detail.currency || 'USD' }}</p>
            </div>
          </div>
        </div>

        <!-- Totals & Commission -->
        <div class="card">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('quotations.totals') }}</h3>
          <div class="space-y-3">
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">{{ t('quotations.subtotal') }}</span>
              <span class="text-gray-900 font-medium">{{ formatCurrency(detail.total) }}</span>
            </div>
            <div v-if="detail.discount_amount" class="flex justify-between text-sm">
              <span class="text-gray-500">{{ t('quotations.discount') }}</span>
              <span class="text-red-600 font-medium">-{{ formatCurrency(detail.discount_amount) }}</span>
            </div>
            <div v-if="detail.tax_amount" class="flex justify-between text-sm">
              <span class="text-gray-500">{{ t('quotations.tax') }}</span>
              <span class="text-gray-900 font-medium">{{ formatCurrency(detail.tax_amount) }}</span>
            </div>
            <div class="flex justify-between text-sm pt-2 border-t border-gray-100">
              <span class="text-gray-900 font-semibold">{{ t('quotations.grand_total') }}</span>
              <span class="text-gray-900 font-bold">{{ formatCurrency(detail.grand_total) }}</span>
            </div>
            <div v-if="detail.commission_amount != null" class="flex justify-between text-sm pt-2 border-t border-gray-100">
              <span class="text-gray-500">{{ t('quotations.commission') }}</span>
              <span class="text-brand-600 font-medium">{{ formatCurrency(detail.commission_amount) }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('quotations.items') }}</h3>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('quotations.item_name') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('quotations.qty') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('quotations.unit_price') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('quotations.amount') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-if="!detail.items?.length">
                <td colspan="5" class="px-4 py-8 text-center text-sm text-gray-400">{{ t('common.no_data') }}</td>
              </tr>
              <tr v-else v-for="(item, idx) in detail.items" :key="idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900">{{ item.item_name }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.qty }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ formatCurrency(item.rate) }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900 text-right">{{ formatCurrency(item.amount) }}</td>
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
import { computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useQuotations } from "@/composables/useQuotations";
import { formatDate, formatCurrency } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const router = useRouter();
const { quotationDetail, updateStatus } = useQuotations();

onMounted(() => {
  quotationDetail.fetch({ params: { name: props.name } });
});

const loading = computed(() => quotationDetail.loading);
const detail = computed(() => quotationDetail.data);

const statusFlow = {
  Draft: [{ status: "Sent", label: "Send to Client", class: "bg-blue-100 text-blue-700 hover:bg-blue-200" }],
  Sent: [{ status: "Under Review", label: "Mark Under Review", class: "bg-yellow-100 text-yellow-700 hover:bg-yellow-200" }],
  "Under Review": [
    { status: "Approved", label: "Approve", class: "bg-green-100 text-green-700 hover:bg-green-200" },
    { status: "Revised", label: "Revise", class: "bg-orange-100 text-orange-700 hover:bg-orange-200" },
    { status: "Rejected", label: "Reject", class: "bg-red-100 text-red-700 hover:bg-red-200" },
  ],
  Revised: [{ status: "Sent", label: "Re-send to Client", class: "bg-blue-100 text-blue-700 hover:bg-blue-200" }],
};

const availableActions = computed(() => {
  return statusFlow[detail.value?.status] || [];
});

async function onUpdateStatus(newStatus) {
  await updateStatus.fetch({
    params: { name: props.name, status: newStatus },
  });
  quotationDetail.fetch({ params: { name: props.name } });
}
</script>
