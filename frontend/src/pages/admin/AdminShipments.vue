<template>
  <div class="animate-fade-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ t('shipments.title') }}</h2>
        <p class="text-gray-500 mt-1">{{ t('shipments.subtitle') }}</p>
      </div>
    </div>

    <!-- Status Filters -->
    <div class="flex items-center gap-2 mb-4 overflow-x-auto">
      <button v-for="s in statusOptions" :key="s.value" @click="onStatusFilter(s.value)"
        class="px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-colors"
        :class="filters.status === s.value ? 'bg-brand-600 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'">
        {{ s.label }}
      </button>
    </div>

    <!-- Data Table -->
    <DataTable
      :title="t('shipments.title')"
      :columns="columns"
      :rows="shipments.data?.data || []"
      :loading="shipments.loading"
      :total="shipments.data?.total || 0"
      :page="page"
      :page-size="pageSize"
      searchable
      @search="onSearch"
      @row-click="onRowClick"
      @page-change="onPageChange"
    >
      <template #cell-name="{ row }">
        <span class="font-medium text-brand-600">{{ row.name }}</span>
      </template>
      <template #cell-client_name="{ row }">
        <span class="text-sm text-gray-900">{{ row.client_name }}</span>
      </template>
      <template #cell-status="{ row }">
        <StatusBadge :status="row.status" />
      </template>
      <template #cell-shipping_method="{ row }">
        <span class="text-sm text-gray-600">{{ row.shipping_method || '-' }}</span>
      </template>
      <template #cell-eta="{ row }">
        <span class="text-sm text-gray-600">{{ row.eta ? formatDate(row.eta) : 'TBD' }}</span>
      </template>
      <template #cell-tracking_number="{ row }">
        <span class="text-sm text-gray-600 font-mono">{{ row.tracking_number || '-' }}</span>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useShipments } from "@/composables/useShipments";
import { formatDate } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { shipments } = useShipments();

const page = ref(1);
const pageSize = ref(20);
const searchQuery = ref("");
const filters = reactive({ status: "" });

const statusOptions = [
  { value: "", label: "All" },
  { value: "Preparing", label: "Preparing" },
  { value: "Quality Check", label: "Quality Check" },
  { value: "At Warehouse", label: "At Warehouse" },
  { value: "Customs Clearance", label: "Customs Clearance" },
  { value: "In Transit", label: "In Transit" },
  { value: "Arrived at Port", label: "Arrived at Port" },
  { value: "Last Mile", label: "Last Mile" },
  { value: "Delivered", label: "Delivered" },
];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "client_name", label: t('shipments.client') },
  { key: "status", label: t('common.status') },
  { key: "shipping_method", label: t('shipments.shipping_method') },
  { key: "eta", label: t('shipments.eta') },
  { key: "tracking_number", label: t('shipments.tracking_number') },
];

function fetchShipments() {
  const params = {
    page: page.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined,
    status: filters.status || undefined,
  };
  shipments.fetch({ params });
}

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
  fetchShipments();
}

function onStatusFilter(status) {
  filters.status = status;
  page.value = 1;
  fetchShipments();
}

function onPageChange(newPage) {
  page.value = newPage;
  fetchShipments();
}

function onRowClick(row) {
  router.push(`/maslak/admin/shipments/${row.name}`);
}

onMounted(() => fetchShipments());
</script>
