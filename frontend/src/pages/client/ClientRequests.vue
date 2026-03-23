<template>
  <div class="animate-fade-in">
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ t('requests.title') }}</h2>
      <p class="text-gray-500 mt-1">{{ t('requests.subtitle') }}</p>
    </div>

    <DataTable
      :title="t('requests.sourcing_requests')"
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

      <template #cell-priority="{ value }">
        <StatusBadge :status="value" />
      </template>

      <template #cell-request_date="{ value }">
        {{ formatDate(value) }}
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useRequests } from "@/composables/useRequests";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { requests } = useRequests();

const statusFilter = ref("");
const searchQuery = ref("");
const page = ref(1);
const pageSize = 20;

const statuses = ["Draft", "Sourcing", "Quoted", "Approved", "Ordered", "Closed", "Cancelled"];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "status", label: t('common.status') },
  { key: "priority", label: t('common.priority') },
  { key: "request_date", label: t('requests.request_date') },
  { key: "sourcing_market", label: t('requests.sourcing_market') },
];

onMounted(() => requests.fetch());

const loading = computed(() => requests.loading);
const rows = computed(() => requests.data || []);

const filteredRows = computed(() => {
  let result = rows.value;
  if (statusFilter.value) {
    result = result.filter((r) => r.status === statusFilter.value);
  }
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase();
    result = result.filter((r) =>
      r.name?.toLowerCase().includes(q) ||
      r.sourcing_market?.toLowerCase().includes(q)
    );
  }
  return result;
});

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
}

function onRowClick(row) {
  router.push(`/maslak/requests/${row.name}`);
}
</script>
