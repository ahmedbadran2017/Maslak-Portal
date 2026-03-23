<template>
  <div class="animate-fade-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ t('invoices.title') }}</h2>
        <p class="text-gray-500 mt-1">{{ t('invoices.subtitle') }}</p>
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
      :title="t('invoices.title')"
      :columns="columns"
      :rows="invoices.data?.data || []"
      :loading="invoices.loading"
      :total="invoices.data?.total || 0"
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
      <template #cell-invoice_type="{ row }">
        <span class="text-sm text-gray-600">{{ row.invoice_type || '-' }}</span>
      </template>
      <template #cell-status="{ row }">
        <StatusBadge :status="row.status" />
      </template>
      <template #cell-grand_total="{ row }">
        <span class="text-sm font-medium text-gray-900">{{ formatCurrency(row.grand_total) }}</span>
      </template>
      <template #cell-paid_amount="{ row }">
        <span class="text-sm text-green-600">{{ formatCurrency(row.paid_amount) }}</span>
      </template>
      <template #cell-balance="{ row }">
        <span class="text-sm font-medium" :class="row.balance > 0 ? 'text-orange-600' : 'text-gray-500'">
          {{ formatCurrency(row.balance) }}
        </span>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useInvoices } from "@/composables/useInvoices";
import { formatCurrency } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { invoices } = useInvoices();

const page = ref(1);
const pageSize = ref(20);
const searchQuery = ref("");
const filters = reactive({ status: "" });

const statusOptions = [
  { value: "", label: "All" },
  { value: "Draft", label: "Draft" },
  { value: "Sent", label: "Sent" },
  { value: "Partially Paid", label: "Partially Paid" },
  { value: "Paid", label: "Paid" },
  { value: "Overdue", label: "Overdue" },
  { value: "Cancelled", label: "Cancelled" },
];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "client_name", label: t('invoices.client') },
  { key: "invoice_type", label: t('invoices.invoice_type') },
  { key: "status", label: t('common.status') },
  { key: "grand_total", label: t('invoices.grand_total') },
  { key: "paid_amount", label: t('invoices.paid_amount') },
  { key: "balance", label: t('invoices.balance') },
];

function fetchInvoices() {
  const params = {
    page: page.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined,
    status: filters.status || undefined,
  };
  invoices.fetch({ params });
}

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
  fetchInvoices();
}

function onStatusFilter(status) {
  filters.status = status;
  page.value = 1;
  fetchInvoices();
}

function onPageChange(newPage) {
  page.value = newPage;
  fetchInvoices();
}

function onRowClick(row) {
  router.push(`/maslak/admin/invoices/${row.name}`);
}

onMounted(() => fetchInvoices());
</script>
