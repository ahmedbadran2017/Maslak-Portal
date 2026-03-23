<template>
  <div class="animate-fade-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ t('clients.title') }}</h2>
        <p class="text-gray-500 mt-1">{{ t('clients.subtitle') }}</p>
      </div>
    </div>

    <!-- Filters -->
    <div class="flex items-center gap-3 mb-4">
      <select v-model="filters.client_type" @change="fetchClients" class="input-field text-sm w-40">
        <option value="">{{ t('clients.all_types') }}</option>
        <option value="Buyer">Buyer</option>
        <option value="Importer">Importer</option>
        <option value="Wholesaler">Wholesaler</option>
        <option value="Retailer">Retailer</option>
      </select>
      <select v-model="filters.portal_access" @change="fetchClients" class="input-field text-sm w-40">
        <option value="">{{ t('clients.all_access') }}</option>
        <option value="1">Portal Enabled</option>
        <option value="0">No Portal</option>
      </select>
    </div>

    <!-- Data Table -->
    <DataTable
      :title="t('clients.title')"
      :columns="columns"
      :rows="clients.data?.data || []"
      :loading="clients.loading"
      :total="clients.data?.total || 0"
      :page="page"
      :page-size="pageSize"
      searchable
      @search="onSearch"
      @row-click="onRowClick"
      @page-change="onPageChange"
    >
      <template #cell-customer_name="{ row }">
        <div class="font-medium text-gray-900">{{ row.customer_name }}</div>
      </template>
      <template #cell-client_type="{ row }">
        <span class="text-sm text-gray-600">{{ row.client_type || '-' }}</span>
      </template>
      <template #cell-sourcing_markets="{ row }">
        <span class="text-sm text-gray-600">{{ row.sourcing_markets || '-' }}</span>
      </template>
      <template #cell-commission_rate="{ row }">
        <span class="text-sm text-gray-600">{{ row.commission_rate ? row.commission_rate + '%' : '-' }}</span>
      </template>
      <template #cell-portal_access="{ row }">
        <span v-if="row.portal_access" class="inline-flex items-center gap-1 text-xs font-medium text-green-700 bg-green-50 px-2 py-0.5 rounded-full">
          <span class="w-1.5 h-1.5 rounded-full bg-green-500" />
          Active
        </span>
        <span v-else class="text-xs text-gray-400">Disabled</span>
      </template>
      <template #cell-account_manager="{ row }">
        <span class="text-sm text-gray-600">{{ row.account_manager || '-' }}</span>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useClients } from "@/composables/useClients";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { clients } = useClients();

const page = ref(1);
const pageSize = ref(20);
const searchQuery = ref("");
const filters = reactive({
  client_type: "",
  portal_access: "",
});

const columns = [
  { key: "customer_name", label: t('clients.customer_name') },
  { key: "client_type", label: t('clients.client_type') },
  { key: "sourcing_markets", label: t('clients.sourcing_markets') },
  { key: "commission_rate", label: t('clients.commission_rate') },
  { key: "portal_access", label: t('clients.portal_access') },
  { key: "account_manager", label: t('clients.account_manager') },
];

function fetchClients() {
  const params = {
    page: page.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined,
    client_type: filters.client_type || undefined,
    portal_access: filters.portal_access || undefined,
  };
  clients.fetch({ params });
}

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
  fetchClients();
}

function onPageChange(newPage) {
  page.value = newPage;
  fetchClients();
}

function onRowClick(row) {
  router.push(`/maslak/admin/clients/${row.name}`);
}

onMounted(() => fetchClients());
</script>
