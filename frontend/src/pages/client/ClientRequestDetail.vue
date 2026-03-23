<template>
  <div class="animate-fade-in">
    <!-- Back link -->
    <router-link to="/maslak/requests" class="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-4">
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
            <p class="text-gray-500 mt-1">{{ t('requests.request_date') }}: {{ formatDate(detail.request_date) }}</p>
          </div>
          <div class="flex items-center gap-3">
            <StatusBadge :status="detail.priority" />
            <StatusBadge :status="detail.status" />
          </div>
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('requests.sourcing_market') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.sourcing_market || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.priority') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.priority || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('requests.expected_delivery') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.expected_delivery_date) || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('common.created') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.creation) }}</div>
          </div>
        </div>

        <div v-if="detail.description" class="mt-6 pt-4 border-t border-gray-100">
          <div class="text-xs font-medium text-gray-500 uppercase mb-2">{{ t('common.description') }}</div>
          <p class="text-sm text-gray-700 whitespace-pre-wrap">{{ detail.description }}</p>
        </div>
      </div>

      <!-- Items Table -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('requests.items') }}</h3>
        <div class="overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('common.item') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('common.description') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('common.qty') }}</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('common.uom') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-for="(item, idx) in detail.items || []" :key="item.name || idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900">{{ item.item_name || item.item_code || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ item.description || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.qty }}</td>
                <td class="px-4 py-3 text-sm text-gray-600">{{ item.uom || '-' }}</td>
              </tr>
              <tr v-if="!detail.items?.length">
                <td colspan="5" class="px-4 py-8 text-center text-sm text-gray-400">{{ t('common.no_data') }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Status Timeline -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('requests.status_timeline') }}</h3>
        <div v-if="detail.status_updates?.length" class="relative pl-6">
          <div class="absolute left-2 top-2 bottom-2 w-0.5 bg-gray-200" />
          <div v-for="(update, idx) in detail.status_updates" :key="idx" class="relative pb-6 last:pb-0">
            <div class="absolute -left-4 top-1 w-3 h-3 rounded-full border-2 border-white"
              :class="idx === 0 ? 'bg-brand-500' : 'bg-gray-300'" />
            <div class="ml-2">
              <div class="flex items-center gap-2">
                <StatusBadge :status="update.status" />
                <span class="text-xs text-gray-400">{{ formatDate(update.date || update.creation) }}</span>
              </div>
              <p v-if="update.comment" class="text-sm text-gray-600 mt-1">{{ update.comment }}</p>
            </div>
          </div>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_data') }}</div>
      </div>

      <!-- Notes -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('common.notes') }}</h3>
        <div v-if="detail.notes?.length" class="space-y-3">
          <div v-for="(note, idx) in detail.notes" :key="idx"
            class="p-3 rounded-lg bg-gray-50 border border-gray-100">
            <div class="flex items-center justify-between mb-1">
              <span class="text-xs font-medium text-gray-700">{{ note.added_by || '-' }}</span>
              <span class="text-xs text-gray-400">{{ formatDate(note.date || note.creation) }}</span>
            </div>
            <p class="text-sm text-gray-600">{{ note.note || note.content }}</p>
          </div>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_notes') }}</div>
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
import { useRequests } from "@/composables/useRequests";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const { requestDetail } = useRequests();

onMounted(() => requestDetail.fetch({ params: { name: props.name } }));

const loading = computed(() => requestDetail.loading);
const detail = computed(() => requestDetail.data);
</script>
