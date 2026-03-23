<template>
  <div class="animate-fade-in">
    <!-- Back link -->
    <router-link to="/maslak/shipments" class="inline-flex items-center text-sm text-gray-500 hover:text-gray-700 mb-4">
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
        <div v-for="i in 5" :key="i" class="skeleton h-10 w-full mb-3" />
      </div>
    </div>

    <template v-else-if="detail">
      <!-- Header -->
      <div class="card mb-6">
        <div class="flex items-start justify-between mb-4">
          <div>
            <h2 class="text-2xl font-bold text-gray-900">{{ detail.name }}</h2>
            <p class="text-gray-500 mt-1">{{ detail.shipping_method }} {{ detail.carrier ? `- ${detail.carrier}` : '' }}</p>
          </div>
          <StatusBadge :status="detail.status" />
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.shipping_method') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.shipping_method || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.carrier') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.carrier || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.tracking_number') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.tracking_number || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.eta') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.eta) || 'TBD' }}</div>
          </div>
        </div>

        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mt-4">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.origin') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.origin || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.destination') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.destination || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.departure_date') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ formatDate(detail.departure_date) || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.sourcing_request') }}</div>
            <div class="text-sm font-medium mt-1">
              <router-link v-if="detail.sourcing_request" :to="`/maslak/requests/${detail.sourcing_request}`" class="text-brand-600 hover:underline">
                {{ detail.sourcing_request }}
              </router-link>
              <span v-else class="text-gray-900">-</span>
            </div>
          </div>
        </div>
      </div>

      <!-- Tracking Timeline -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-6">{{ t('shipments.tracking_timeline') }}</h3>
        <div v-if="detail.status_updates?.length" class="relative pl-8">
          <div class="absolute left-3 top-1 bottom-1 w-0.5 bg-gray-200" />
          <div v-for="(update, idx) in detail.status_updates" :key="idx" class="relative pb-8 last:pb-0">
            <!-- Colored dot -->
            <div class="absolute -left-5 top-0.5 w-4 h-4 rounded-full border-2 border-white shadow-sm"
              :class="timelineDotClass(update.status, idx)" />
            <div class="ml-2">
              <div class="flex items-center gap-3 mb-1">
                <StatusBadge :status="update.status" />
                <span class="text-xs text-gray-400">{{ formatDate(update.date || update.creation) }}</span>
              </div>
              <p v-if="update.location" class="text-sm text-gray-600">
                <svg class="w-3.5 h-3.5 inline-block mr-1 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
                {{ update.location }}
              </p>
              <p v-if="update.comment || update.note" class="text-sm text-gray-500 mt-1">{{ update.comment || update.note }}</p>
            </div>
          </div>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('shipments.no_tracking_updates') }}</div>
      </div>

      <!-- Cargo Details -->
      <div class="card mb-6">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.cargo_details') }}</h3>
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.total_weight') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.total_weight ? `${detail.total_weight} kg` : '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.total_volume') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.total_volume ? `${detail.total_volume} CBM` : '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.packages') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.total_packages || detail.packages || '-' }}</div>
          </div>
          <div>
            <div class="text-xs font-medium text-gray-500 uppercase">{{ t('shipments.container_number') }}</div>
            <div class="text-sm font-medium text-gray-900 mt-1">{{ detail.container_number || '-' }}</div>
          </div>
        </div>

        <!-- Items in shipment -->
        <div v-if="detail.items?.length" class="mt-6 overflow-x-auto">
          <table class="w-full">
            <thead>
              <tr class="bg-gray-50 border-b border-gray-100">
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">#</th>
                <th class="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">{{ t('common.item') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('common.qty') }}</th>
                <th class="px-4 py-3 text-right text-xs font-medium text-gray-500 uppercase">{{ t('shipments.weight') }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-gray-50">
              <tr v-for="(item, idx) in detail.items" :key="item.name || idx" class="hover:bg-gray-50/50">
                <td class="px-4 py-3 text-sm text-gray-500">{{ idx + 1 }}</td>
                <td class="px-4 py-3 text-sm font-medium text-gray-900">{{ item.item_name || item.item_code || '-' }}</td>
                <td class="px-4 py-3 text-sm text-gray-900 text-right">{{ item.qty }}</td>
                <td class="px-4 py-3 text-sm text-gray-600 text-right">{{ item.weight ? `${item.weight} kg` : '-' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Documents -->
      <div class="card">
        <h3 class="font-semibold text-gray-900 mb-4">{{ t('shipments.documents') }}</h3>
        <div v-if="detail.documents?.length" class="space-y-2">
          <a v-for="(doc, idx) in detail.documents" :key="idx"
            :href="doc.file_url || doc.url" target="_blank"
            class="flex items-center gap-3 p-3 rounded-lg hover:bg-gray-50 transition-colors border border-gray-100">
            <svg class="w-5 h-5 text-gray-400 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z"/></svg>
            <div class="flex-1 min-w-0">
              <div class="text-sm font-medium text-gray-900 truncate">{{ doc.file_name || doc.name || doc.document_type || 'Document' }}</div>
              <div class="text-xs text-gray-400">{{ doc.document_type || '' }}</div>
            </div>
            <svg class="w-4 h-4 text-gray-400 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14"/></svg>
          </a>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('shipments.no_documents') }}</div>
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
import { useShipments } from "@/composables/useShipments";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const props = defineProps({
  name: { type: String, required: true },
});

const { t } = useI18n();
const { shipmentDetail } = useShipments();

onMounted(() => shipmentDetail.fetch({ params: { name: props.name } }));

const loading = computed(() => shipmentDetail.loading);
const detail = computed(() => shipmentDetail.data);

function timelineDotClass(status, idx) {
  const colorMap = {
    "Preparing": "bg-gray-400",
    "Quality Check": "bg-yellow-400",
    "At Warehouse": "bg-blue-400",
    "Customs Clearance": "bg-orange-400",
    "In Transit": "bg-purple-500",
    "Arrived at Port": "bg-indigo-500",
    "Last Mile": "bg-cyan-500",
    "Delivered": "bg-green-500",
  };
  if (idx === 0) return colorMap[status] || "bg-brand-500";
  return colorMap[status] || "bg-gray-300";
}
</script>
