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
      <!-- Invoice Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between">
          <div>
            <div class="flex items-center gap-3">
              <h2 class="text-2xl font-bold text-gray-900">{{ detail.name }}</h2>
              <StatusBadge :status="detail.status" />
            </div>
            <p class="text-gray-500 mt-1">{{ detail.client_name }} &middot; {{ detail.invoice_type || 'Invoice' }}</p>
          </div>
          <div class="text-right">
            <div class="text-sm text-gray-500">{{ t('invoices.balance') }}</div>
            <div class="text-2xl font-bold" :class="detail.balance > 0 ? 'text-orange-600' : 'text-green-600'">
              {{ formatCurrency(detail.balance) }}
            </div>
          </div>
        </div>
      </div>

      <!-- Details & Payment -->
      <div class="grid lg:grid-cols-3 gap-6 mb-6">
        <!-- Invoice Info -->
        <div class="card lg:col-span-2">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('invoices.details') }}</h3>
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="label">{{ t('invoices.client') }}</label>
              <p class="text-sm text-gray-900">{{ detail.client_name }}</p>
            </div>
            <div>
              <label class="label">{{ t('invoices.invoice_type') }}</label>
              <p class="text-sm text-gray-900">{{ detail.invoice_type || '-' }}</p>
            </div>
            <div>
              <label class="label">{{ t('invoices.posting_date') }}</label>
              <p class="text-sm text-gray-900">{{ formatDate(detail.posting_date) }}</p>
            </div>
            <div>
              <label class="label">{{ t('invoices.due_date') }}</label>
              <p class="text-sm text-gray-900">{{ detail.due_date ? formatDate(detail.due_date) : '-' }}</p>
            </div>
          </div>
        </div>

        <!-- Totals -->
        <div class="card">
          <h3 class="font-semibold text-gray-900 mb-4">{{ t('invoices.summary') }}</h3>
          <div class="space-y-3">
            <div class="flex justify-between text-sm">
              <span class="text-gray-500">{{ t('invoices.subtotal') }}</span>
              <span class="text-gray-900 font-medium">{{ formatCurrency(detail.total) }}</span>
            </div>
            <div v-if="detail.tax_amount" class="flex justify-between text-sm">
              <span class="text-gray-500">{{ t('invoices.tax') }}</span>
              <span class="text-gray-900 font-medium">{{ formatCurrency(detail.tax_amount) }}</span>
            </div>
            <div class="flex justify-between text-sm pt-2 border-t border-gray-100">
              <span class="text-gray-900 font-semibold">{{ t('invoices.grand_total') }}</span>
              <span class="text-gray-900 font-bold">{{ formatCurrency(detail.grand_total) }}</span>
            </div>
            <div class="flex justify-between text-sm">
              <span class="text-green-600">{{ t('invoices.paid_amount') }}</span>
              <span class="text-green-600 font-medium">{{ formatCurrency(detail.paid_amount) }}</span>
            </div>
            <div class="flex justify-between text-sm pt-2 border-t border-gray-100">
              <span class="text-gray-900 font-semibold">{{ t('invoices.balance') }}</span>
              <span class="font-bold" :class="detail.balance > 0 ? 'text-orange-600' : 'text-green-600'">
                {{ formatCurrency(detail.balance) }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('invoices.items') }}</h3>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('invoices.item_name') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('invoices.qty') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('invoices.rate') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('invoices.amount') }}</th>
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

      <!-- Record Payment Section -->
      <div v-if="detail.balance > 0" class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('invoices.record_payment') }}</h3>
        <div class="grid md:grid-cols-3 gap-4">
          <div>
            <label class="label">{{ t('invoices.payment_amount') }}</label>
            <input v-model.number="paymentForm.amount" type="number" step="0.01" class="input-field" :placeholder="detail.balance" />
          </div>
          <div>
            <label class="label">{{ t('invoices.payment_date') }}</label>
            <input v-model="paymentForm.payment_date" type="date" class="input-field" />
          </div>
          <div>
            <label class="label">{{ t('invoices.payment_method') }}</label>
            <select v-model="paymentForm.payment_method" class="input-field">
              <option value="Bank Transfer">Bank Transfer</option>
              <option value="Cash">Cash</option>
              <option value="Credit Card">Credit Card</option>
              <option value="Wire Transfer">Wire Transfer</option>
              <option value="Other">Other</option>
            </select>
          </div>
        </div>
        <div class="mt-3">
          <label class="label">{{ t('invoices.reference') }}</label>
          <input v-model="paymentForm.reference" type="text" class="input-field" :placeholder="t('invoices.reference_placeholder')" />
        </div>
        <div class="flex justify-end mt-4">
          <button @click="onRecordPayment" :disabled="recordPayment.loading || !paymentForm.amount" class="btn-primary">
            {{ recordPayment.loading ? t('common.loading') : t('invoices.record_payment') }}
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
import { useInvoices } from "@/composables/useInvoices";
import { formatDate, formatCurrency } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const router = useRouter();
const { invoiceDetail, recordPayment } = useInvoices();

const paymentForm = reactive({
  amount: null,
  payment_date: new Date().toISOString().split("T")[0],
  payment_method: "Bank Transfer",
  reference: "",
});

onMounted(() => {
  invoiceDetail.fetch({ params: { name: props.name } });
});

const loading = computed(() => invoiceDetail.loading);
const detail = computed(() => invoiceDetail.data);

async function onRecordPayment() {
  await recordPayment.fetch({
    params: {
      name: props.name,
      ...paymentForm,
    },
  });
  paymentForm.amount = null;
  paymentForm.reference = "";
  invoiceDetail.fetch({ params: { name: props.name } });
}
</script>
