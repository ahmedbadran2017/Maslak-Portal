<template>
  <div class="animate-fade-in">
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ t('shipments.title') }}</h2>
      <p class="text-gray-500 mt-1">{{ t('shipments.subtitle') }}</p>
    </div>

    <DataTable
      :title="t('shipments.all_shipments')"
      :columns="columns"
      :rows="filteredRows"
      :loading="loading"
      :total="filteredRows.length"
      :page="page"
      :page-size="pageSize"
      @row-click="onRowClick"
      @search="onSearch"
      @page-change="page = $event"
    >
      <template #actions>
        <select v-model="statusFilter" class="input-field text-sm w-40">
          <option value="">{{ t('common.all_statuses') }}</option>
          <option v-for="s in statuses" :key="s" :value="s">{{ s }}</option>
        </select>
      </template>

      <template #cell-status="{ value }">
        <StatusBadge :status="value" />
      </template>

      <template #cell-eta="{ value }">
        {{ formatDate(value) }}
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useShipments } from "@/composables/useShipments";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { shipments } = useShipments();

const statusFilter = ref("");
const searchQuery = ref("");
const page = ref(1);
const pageSize = 20;

const statuses = [
  "Preparing", "Quality Check", "At Warehouse", "Customs Clearance",
  "In Transit", "Arrived at Port", "Last Mile", "Delivered", "Cancelled",
];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "status", label: t('common.status') },
  { key: "shipping_method", label: t('shipments.shipping_method') },
  { key: "carrier", label: t('shipments.carrier') },
  { key: "eta", label: t('shipments.eta') },
];

onMounted(() => shipments.fetch());

const loading = computed(() => shipments.loading);
const rows = computed(() => shipments.data || []);

const filteredRows = computed(() => {
  let result = rows.value;
  if (statusFilter.value) {
    result = result.filter((r) => r.status === statusFilter.value);
  }
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase();
    result = result.filter((r) =>
      r.name?.toLowerCase().includes(q) ||
      r.carrier?.toLowerCase().includes(q) ||
      r.shipping_method?.toLowerCase().includes(q)
    );
  }
  return result;
});

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
}

function onRowClick(row) {
  router.push(`/maslak/shipments/${row.name}`);
}
</script>
