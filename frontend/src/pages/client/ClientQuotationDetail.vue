<template>
  <div class="animate-fade-in">
    <!-- Back link -->
    <router-link to="/maslak/quotations" class="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-4">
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
            <p class="text-gray-500 mt-1">
              {{ t('quotations.sourcing_request') }}:
              <router-link v-if="detail.sourcing_request" :to="`/maslak/requests/${detail.sourcing_request}`" class="text-brand-600 hover:underline">
                {{ detail.sourcing_request }}
              </router-link>
              <span v-else>-</span>
            </p>
          </div>
          <StatusBadge :status="detail.status" />
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.grand_total') }}</div>
            <div class="text-lg font-bold text-gray-900 mt-1">{{ formatCurrency(detail.grand_total) }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('quotations.validity_date') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.validity_date) || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.currency') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.currency || 'USD' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.created') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.creation) }}</div>
          </div>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('quotations.items') }}</h3>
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
              <tr>
                <td colspan="5" class="px-4 py-3 text-sm font-semibold text-gray-700 text-right">{{ t('common.grand_total') }}</td>
                <td class="px-4 py-3 text-sm font-bold text-gray-900 text-right">{{ formatCurrency(detail.grand_total) }}</td>
              </tr>
            </tfoot>
          </table>
        </div>
      </div>

      <!-- Notes / Terms -->
      <div v-if="detail.notes || detail.terms" class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('quotations.terms_and_notes') }}</h3>
        <div v-if="detail.terms" class="mb-4">
          <div class="text-xs font-medium text-gray-500 uppercase mb-1">{{ t('quotations.terms') }}</div>
          <p class="text-sm text-gray-700 whitespace-pre-wrap">{{ detail.terms }}</p>
        </div>
        <div v-if="detail.notes">
          <div class="text-xs font-medium text-gray-500 uppercase mb-1">{{ t('common.notes') }}</div>
          <p class="text-sm text-gray-700 whitespace-pre-wrap">{{ detail.notes }}</p>
        </div>
      </div>

      <!-- Approve / Reject Actions -->
      <div v-if="canRespond" class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('quotations.your_response') }}</h3>
        <div class="mb-4">
          <label class="text-sm font-medium text-gray-700 block mb-1">{{ t('quotations.feedback') }}</label>
          <textarea v-model="feedback" rows="3" class="input-field w-full"
            :placeholder="t('quotations.feedback_placeholder')" />
        </div>
        <div class="flex items-center gap-3">
          <button @click="respond('Approved')" :disabled="submitting"
            class="btn-primary px-6 py-2 text-sm font-medium">
            {{ submitting ? t('common.saving') : t('quotations.approve') }}
          </button>
          <button @click="respond('Rejected')" :disabled="submitting"
            class="btn-ghost px-6 py-2 text-sm font-medium text-red-600 hover:bg-red-50">
            {{ t('quotations.reject') }}
          </button>
        </div>
        <p v-if="responseError" class="text-sm text-red-600 mt-2">{{ responseError }}</p>
      </div>
    </template>

    <!-- Not found -->
    <div v-else class="card text-center py-12">
      <p class="text-gray-400">{{ t('common.not_found') }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useQuotations } from "@/composables/useQuotations";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const { quotationDetail, updateStatus } = useQuotations();

const feedback = ref("");
const submitting = ref(false);
const responseError = ref("");

onMounted(() => quotationDetail.fetch({ params: { name: props.name } }));

const loading = computed(() => quotationDetail.loading);
const detail = computed(() => quotationDetail.data);

const canRespond = computed(() => {
  const s = detail.value?.status;
  return s === "Sent" || s === "Under Review";
});

async function respond(newStatus) {
  submitting.value = true;
  responseError.value = "";
  try {
    await updateStatus.submit({
      params: {
        name: props.name,
        status: newStatus,
        feedback: feedback.value,
      },
    });
    await quotationDetail.fetch({ params: { name: props.name } });
  } catch (e) {
    responseError.value = e?.message || t('common.error_occurred');
  } finally {
    submitting.value = false;
  }
}
</script>
