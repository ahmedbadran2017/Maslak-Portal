<template>
  <div class="animate-fade-in">
    <!-- Header -->
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ t('dashboard.admin_title') }}</h2>
      <p class="text-gray-500 mt-1">{{ t('dashboard.admin_subtitle') }}</p>
    </div>

    <!-- KPI Cards -->
    <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
      <div v-for="(kpi, i) in kpiCards" :key="kpi.key" class="card animate-fade-in-up" :class="`stagger-${i + 1}`">
        <div class="text-xs font-medium text-gray-500 uppercase tracking-wide">{{ kpi.label }}</div>
        <div v-if="loading" class="skeleton h-8 w-20 mt-2" />
        <div v-else class="text-2xl font-bold mt-1" :class="kpi.color">{{ kpi.value }}</div>
      </div>
    </div>

    <!-- Content Grid -->
    <div class="grid lg:grid-cols-2 gap-6 mb-6">
      <!-- Recent Requests -->
      <div class="card">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-semibold text-gray-900">{{ t('dashboard.recent_requests') }}</h3>
          <router-link to="/maslak/admin/requests" class="text-sm text-brand-600 hover:underline">{{ t('common.view_all') }}</router-link>
        </div>
        <div v-if="loading" class="space-y-3">
          <div v-for="i in 5" :key="i" class="skeleton h-12 w-full" />
        </div>
        <div v-else-if="data?.recent_requests?.length" class="space-y-2">
          <router-link v-for="req in data.recent_requests" :key="req.name" :to="`/maslak/admin/requests/${req.name}`"
            class="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors">
            <div>
              <div class="text-sm font-medium text-gray-900">{{ req.name }}</div>
              <div class="text-xs text-gray-500">{{ req.client_name }} &middot; {{ formatDate(req.request_date || req.modified) }}</div>
            </div>
            <StatusBadge :status="req.status" />
          </router-link>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_data') }}</div>
      </div>

      <!-- Top Clients by Revenue -->
      <div class="card">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-semibold text-gray-900">{{ t('dashboard.top_clients') }}</h3>
          <router-link to="/maslak/admin/clients" class="text-sm text-brand-600 hover:underline">{{ t('common.view_all') }}</router-link>
        </div>
        <div v-if="loading" class="space-y-3">
          <div v-for="i in 5" :key="i" class="skeleton h-12 w-full" />
        </div>
        <div v-else-if="data?.top_clients?.length" class="space-y-2">
          <router-link v-for="c in data.top_clients" :key="c.name" :to="`/maslak/admin/clients/${c.name}`"
            class="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors">
            <div>
              <div class="text-sm font-medium text-gray-900">{{ c.customer_name }}</div>
              <div class="text-xs text-gray-500">{{ c.total_orders || 0 }} orders</div>
            </div>
            <div class="text-sm font-semibold text-green-600">{{ formatCurrency(c.revenue) }}</div>
          </router-link>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_data') }}</div>
      </div>
    </div>

    <!-- Revenue by Month Chart -->
    <div class="card">
      <h3 class="font-semibold text-gray-900 mb-4">{{ t('dashboard.revenue_by_month') }}</h3>
      <div v-if="loading" class="skeleton h-48 w-full" />
      <div v-else-if="data?.revenue_by_month?.length" class="flex items-end gap-2 h-48">
        <div v-for="(month, i) in data.revenue_by_month" :key="i"
          class="flex-1 flex flex-col items-center justify-end h-full">
          <div class="text-xs font-semibold text-gray-700 mb-1">{{ formatCurrency(month.total) }}</div>
          <div class="w-full rounded-t-md transition-all duration-500"
            :style="{ height: barHeight(month.total) + '%', backgroundColor: barColor(i) }" />
          <div class="text-xs text-gray-500 mt-2">{{ month.month }}</div>
        </div>
      </div>
      <div v-else class="text-sm text-gray-400 text-center py-12">{{ t('common.no_data') }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useDashboard } from "@/composables/useDashboard";
import { formatDate, formatCurrency } from "@/utils/helpers";
import StatusBadge from "@/components/shared/StatusBadge.vue";

const { t } = useI18n();
const { adminDashboard } = useDashboard();

onMounted(() => adminDashboard.fetch());

const loading = computed(() => adminDashboard.loading);
const data = computed(() => adminDashboard.data);

const kpiCards = computed(() => {
  const kpis = data.value?.kpis || {};
  return [
    { key: "total_clients", label: t('dashboard.total_clients'), value: kpis.total_clients || 0, color: "text-gray-900" },
    { key: "total_requests", label: t('dashboard.total_requests'), value: kpis.total_requests || 0, color: "text-gray-900" },
    { key: "active_requests", label: t('dashboard.active_requests'), value: kpis.active_requests || 0, color: "text-blue-600" },
    { key: "total_quotations", label: t('dashboard.total_quotations'), value: kpis.total_quotations || 0, color: "text-gray-900" },
    { key: "pending_quotations", label: t('dashboard.pending_quotations'), value: kpis.pending_quotations || 0, color: "text-yellow-600" },
    { key: "total_revenue", label: t('dashboard.total_revenue'), value: formatCurrency(kpis.total_revenue), color: "text-green-600" },
    { key: "outstanding", label: t('dashboard.outstanding'), value: formatCurrency(kpis.outstanding), color: "text-orange-600" },
    { key: "active_shipments", label: t('dashboard.active_shipments'), value: kpis.active_shipments || 0, color: "text-purple-600" },
  ];
});

const maxRevenue = computed(() => {
  const months = data.value?.revenue_by_month || [];
  return Math.max(...months.map((m) => m.total || 0), 1);
});

function barHeight(total) {
  return Math.max(((total || 0) / maxRevenue.value) * 100, 4);
}

const barColors = [
  "#df6108", "#f59e0b", "#10b981", "#3b82f6", "#8b5cf6",
  "#ec4899", "#ef4444", "#14b8a6", "#6366f1", "#f97316",
  "#84cc16", "#06b6d4",
];

function barColor(index) {
  return barColors[index % barColors.length];
}
</script>
