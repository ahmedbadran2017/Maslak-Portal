<template>
  <div class="animate-fade-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ t('quotations.title') }}</h2>
        <p class="text-gray-500 mt-1">{{ t('quotations.subtitle') }}</p>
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
      :title="t('quotations.title')"
      :columns="columns"
      :rows="quotations.data?.data || []"
      :loading="quotations.loading"
      :total="quotations.data?.total || 0"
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
      <template #cell-sourcing_request="{ row }">
        <span class="text-sm text-gray-600">{{ row.sourcing_request || '-' }}</span>
      </template>
      <template #cell-client_name="{ row }">
        <span class="text-sm text-gray-900">{{ row.client_name }}</span>
      </template>
      <template #cell-status="{ row }">
        <StatusBadge :status="row.status" />
      </template>
      <template #cell-grand_total="{ row }">
        <span class="text-sm font-medium text-gray-900">{{ formatCurrency(row.grand_total) }}</span>
      </template>
      <template #cell-validity_date="{ row }">
        <span class="text-sm text-gray-600">{{ row.validity_date ? formatDate(row.validity_date) : '-' }}</span>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useQuotations } from "@/composables/useQuotations";
import { formatDate, formatCurrency } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { quotations } = useQuotations();

const page = ref(1);
const pageSize = ref(20);
const searchQuery = ref("");
const filters = reactive({ status: "" });

const statusOptions = [
  { value: "", label: "All" },
  { value: "Draft", label: "Draft" },
  { value: "Sent", label: "Sent" },
  { value: "Under Review", label: "Under Review" },
  { value: "Approved", label: "Approved" },
  { value: "Revised", label: "Revised" },
  { value: "Rejected", label: "Rejected" },
];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "sourcing_request", label: t('quotations.sourcing_request') },
  { key: "client_name", label: t('quotations.client') },
  { key: "status", label: t('common.status') },
  { key: "grand_total", label: t('quotations.grand_total') },
  { key: "validity_date", label: t('quotations.validity_date') },
];

function fetchQuotations() {
  const params = {
    page: page.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined,
    status: filters.status || undefined,
  };
  quotations.fetch({ params });
}

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
  fetchQuotations();
}

function onStatusFilter(status) {
  filters.status = status;
  page.value = 1;
  fetchQuotations();
}

function onPageChange(newPage) {
  page.value = newPage;
  fetchQuotations();
}

function onRowClick(row) {
  router.push(`/maslak/admin/quotations/${row.name}`);
}

onMounted(() => fetchQuotations());
</script>
