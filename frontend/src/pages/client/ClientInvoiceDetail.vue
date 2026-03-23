<template>
  <div class="animate-fade-in">
    <!-- Back link -->
    <router-link to="/maslak/invoices" class="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-4">
      <svg class="w-4 h-4 mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
      {{ t('common.back_to_list') }}
    </router-link>

    <!-- Loading skeleton -->
    <div v-if="loading" class="space-y-6">
      <div class="card">
        <div class="skeleton h-8 w-64 mb-4" />
        <div class="skeleton h-4 w-48 mb-2" />
        <div class="skeleton h-4 w-32" />
      </div>
      <div class="card">
        <div class="skeleton h-6 w-40 mb-4" />
        <div v-for="i in 3" :key="i" class="skeleton h-12 w-full mb-2" />
      </div>
    </div>

    <template v-else-if="detail">
      <!-- Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between mb-4">
          <div>
            <h2 class="text-2xl font-bold text-gray-900">{{ detail.name }}</h2>
            <p class="text-gray-500 mt-1">{{ detail.invoice_type || t('invoices.invoice') }}</p>
          </div>
          <StatusBadge :status="detail.status" />
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.grand_total') }}</div>
            <div class="text-lg font-bold text-gray-900 mt-1">{{ formatCurrency(detail.grand_total) }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('invoices.paid_amount') }}</div>
            <div class="text-lg font-bold text-green-600 mt-1">{{ formatCurrency(detail.paid_amount) }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('invoices.balance') }}</div>
            <div class="text-lg font-bold mt-1" :class="detail.balance > 0 ? 'text-orange-600' : 'text-green-600'">
              {{ formatCurrency(detail.balance) }}
            </div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('invoices.due_date') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.due_date) || '-' }}</div>
          </div>
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-4">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('invoices.invoice_date') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.invoice_date || detail.creation) }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.currency') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.currency || 'USD' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('invoices.sourcing_request') }}</div>
            <div class="text-sm font-medium mt-1">
              <router-link v-if="detail.sourcing_request" :to="`/maslak/requests/${detail.sourcing_request}`" class="text-brand-600 hover:underline">
                {{ detail.sourcing_request }}
              </router-link>
              <span v-else class="text-gray-900">-</span>
            </div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('invoices.quotation') }}</div>
            <div class="text-sm font-medium mt-1">
              <router-link v-if="detail.quotation" :to="`/maslak/quotations/${detail.quotation}`" class="text-brand-600 hover:underline">
                {{ detail.quotation }}
              </router-link>
              <span v-else class="text-gray-900">-</span>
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
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('common.item') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('common.description') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('common.qty') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('common.rate') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('common.amount') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-for="(item, idx) in detail.items || []" :key="item.name || idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900">{{ item.item_name || item.item_code || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ item.description || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.qty }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ formatCurrency(item.rate) }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900 text-right">{{ formatCurrency(item.amount) }}</td>
              </tr>
              <tr v-if="!detail.items?.length">
                <td colspan="6" class="px-4 py-8 text-center text-sm text-gray-400">{{ t('common.no_data') }}</td>
              </tr>
            </tbody>
            <tfoot v-if="detail.items?.length" class="border-t border-gray-200">
              <tr v-if="detail.subtotal != null">
                <td colspan="5" class="px-4 py-2 text-sm text-gray-600 text-right">{{ t('invoices.subtotal') }}</td>
                <td class="px-4 py-2 text-sm text-gray-900 text-right">{{ formatCurrency(detail.subtotal) }}</td>
              </tr>
              <tr v-if="detail.tax_amount != null">
                <td colspan="5" class="px-4 py-2 text-sm text-gray-600 text-right">{{ t('invoices.tax') }}</td>
                <td class="px-4 py-2 text-sm text-gray-900 text-right">{{ formatCurrency(detail.tax_amount) }}</td>
              </tr>
              <tr>
                <td colspan="5" class="px-4 py-3 text-sm font-semibold text-gray-700 text-right">{{ t('common.grand_total') }}</td>
                <td class="px-4 py-3 text-sm font-bold text-gray-900 text-right">{{ formatCurrency(detail.grand_total) }}</td>
              </tr>
            </tfoot>
          </table>
        </div>
      </div>

      <!-- Payment Info -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('invoices.payment_info') }}</h3>
        <div v-if="detail.payments?.length" class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('invoices.payment_date') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('invoices.payment_method') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('invoices.reference') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('common.amount') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-for="(payment, idx) in detail.payments" :key="idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-900">{{ formatDate(payment.payment_date || payment.date) }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ payment.payment_method || payment.mode_of_payment || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ payment.reference || payment.reference_no || '-' }}</td>
                <td class="px-4 py-3 text-sm font-medium text-green-600 text-right">{{ formatCurrency(payment.amount) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('invoices.no_payments') }}</div>
      </div>
    </template>

    <!-- Not found -->
    <div v-else class="card text-center py-12">
      <p class="text-gray-400">{{ t('common.not_found') }}</p>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useInvoices } from "@/composables/useInvoices";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const { invoiceDetail } = useInvoices();

onMounted(() => invoiceDetail.fetch({ params: { name: props.name } }));

const loading = computed(() => invoiceDetail.loading);
const detail = computed(() => invoiceDetail.data);
</script>
