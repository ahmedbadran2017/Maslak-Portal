<template>
  <div class="animate-fade-in">
    <!-- Header -->
    <div class="flex items-center justify-between mb-6">
      <div>
        <h2 class="text-2xl font-bold text-gray-900">{{ t('requests.title') }}</h2>
        <p class="text-gray-500 mt-1">{{ t('requests.subtitle') }}</p>
      </div>
      <button @click="showCreateModal = true" class="btn-primary">
        <svg class="w-4 h-4 mr-1.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" /></svg>
        {{ t('requests.create') }}
      </button>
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
      :title="t('requests.title')"
      :columns="columns"
      :rows="requests.data?.data || []"
      :loading="requests.loading"
      :total="requests.data?.total || 0"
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
      <template #cell-priority="{ row }">
        <StatusBadge :status="row.priority" />
      </template>
      <template #cell-request_date="{ row }">
        <span class="text-sm text-gray-600">{{ formatDate(row.request_date) }}</span>
      </template>
      <template #cell-sourcing_market="{ row }">
        <span class="text-sm text-gray-600">{{ row.sourcing_market || '-' }}</span>
      </template>
    </DataTable>

    <!-- Create Modal -->
    <teleport to="body">
      <div v-if="showCreateModal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/40">
        <div class="bg-white rounded-xl shadow-xl w-full max-w-lg mx-4 p-6 animate-fade-in-up">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold text-gray-900">{{ t('requests.create') }}</h3>
            <button @click="showCreateModal = false" class="text-gray-400 hover:text-gray-600">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
            </button>
          </div>
          <div class="space-y-4">
            <div>
              <label class="label">{{ t('requests.client') }}</label>
              <input v-model="createForm.client" type="text" class="input-field" :placeholder="t('requests.client_placeholder')" />
            </div>
            <div>
              <label class="label">{{ t('requests.priority') }}</label>
              <select v-model="createForm.priority" class="input-field">
                <option value="Normal">Normal</option>
                <option value="Urgent">Urgent</option>
                <option value="Critical">Critical</option>
              </select>
            </div>
            <div>
              <label class="label">{{ t('requests.sourcing_market') }}</label>
              <input v-model="createForm.sourcing_market" type="text" class="input-field" placeholder="e.g. China" />
            </div>
            <div>
              <label class="label">{{ t('requests.notes') }}</label>
              <textarea v-model="createForm.notes" rows="3" class="input-field" :placeholder="t('requests.notes_placeholder')" />
            </div>
          </div>
          <div class="flex justify-end gap-3 mt-6">
            <button @click="showCreateModal = false" class="btn-ghost">{{ t('common.cancel') }}</button>
            <button @click="onCreate" :disabled="createRequest.loading" class="btn-primary">
              {{ createRequest.loading ? t('common.loading') : t('common.create') }}
            </button>
          </div>
        </div>
      </div>
    </teleport>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useRouter } from "vue-router";
import { useRequests } from "@/composables/useRequests";
import { formatDate } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";
import DataTable from "@/components/shared/DataTable.vue";

const { t } = useI18n();
const router = useRouter();
const { requests, createRequest } = useRequests();

const page = ref(1);
const pageSize = ref(20);
const searchQuery = ref("");
const showCreateModal = ref(false);
const filters = reactive({ status: "" });

const createForm = reactive({
  client: "",
  priority: "Normal",
  sourcing_market: "",
  notes: "",
});

const statusOptions = [
  { value: "", label: "All" },
  { value: "Draft", label: "Draft" },
  { value: "Sourcing", label: "Sourcing" },
  { value: "Quoted", label: "Quoted" },
  { value: "Approved", label: "Approved" },
  { value: "Ordered", label: "Ordered" },
  { value: "Closed", label: "Closed" },
  { value: "Cancelled", label: "Cancelled" },
];

const columns = [
  { key: "name", label: t('common.id') },
  { key: "client_name", label: t('requests.client') },
  { key: "status", label: t('common.status') },
  { key: "priority", label: t('requests.priority') },
  { key: "request_date", label: t('requests.request_date') },
  { key: "sourcing_market", label: t('requests.sourcing_market') },
];

function fetchRequests() {
  const params = {
    page: page.value,
    page_size: pageSize.value,
    search: searchQuery.value || undefined,
    status: filters.status || undefined,
  };
  requests.fetch({ params });
}

function onSearch(query) {
  searchQuery.value = query;
  page.value = 1;
  fetchRequests();
}

function onStatusFilter(status) {
  filters.status = status;
  page.value = 1;
  fetchRequests();
}

function onPageChange(newPage) {
  page.value = newPage;
  fetchRequests();
}

function onRowClick(row) {
  router.push(`/maslak/admin/requests/${row.name}`);
}

async function onCreate() {
  await createRequest.fetch({ params: createForm });
  showCreateModal.value = false;
  Object.assign(createForm, { client: "", priority: "Normal", sourcing_market: "", notes: "" });
  fetchRequests();
}

onMounted(() => fetchRequests());
</script>
