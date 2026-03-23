<template>
  <div class="animate-fade-in">
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ t('invoices.title') }}</h2>
      <p class="text-gray-500 mt-1">{{ t('invoices.subtitle') }}</p>
    </div>

    <DataTable
      :title="t('invoices.all_invoices')"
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

      <template #cell-grand_total="{ value }">
        {{ formatCurrency(value) }}
      </template>

      <template #cell-balance="{ value }">
        <span :class="value > 0 ? 'text-orange-600 font-medium' : 'text-green-600'">
          {{ formatCurrency(value) }}
        </span>
      </template>

      <template #cell-due_date="{ value }">
        {{ formatDate(value) }}
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useInvoices } from "@/composables/useInvoices";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { invoices } = useInvoices();

const statusFilter = ref("");
const searchQuery = ref("");
const page = ref(1);
const pageSize = 20;

const statuses = ["Draft", "Sent", "Partially Paid", "Paid", "Overdue", "Cancelled"];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "invoice_type", label: t('invoices.invoice_type') },
  { key: "status", label: t('common.status') },
  { key: "grand_total", label: t('common.grand_total') },
  { key: "due_date", label: t('invoices.due_date') },
  { key: "balance", label: t('invoices.balance') },
];

onMounted(() => invoices.fetch());

const loading = computed(() => invoices.loading);
const rows = computed(() => invoices.data || []);

const filteredRows = computed(() => {
  let result = rows.value;
  if (statusFilter.value) {
    result = result.filter((r) => r.status === statusFilter.value);
  }
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase();
    result = result.filter((r) =>
      r.name?.toLowerCase().includes(q) ||
      r.invoice_type?.toLowerCase().includes(q)
    );
  }
  return result;
});

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
}

function onRowClick(row) {
  router.push(`/maslak/invoices/${row.name}`);
}
</script>
