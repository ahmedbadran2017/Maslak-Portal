<template>
  <div class="animate-fade-in">
    <!-- Welcome -->
    <div class="mb-6">
      <h2 class="text-2xl font-bold text-gray-900">{{ t('dashboard.welcome') }}, {{ client?.customer_name || '' }}</h2>
      <p class="text-gray-500 mt-1">Track your sourcing requests, quotations, and shipments</p>
    </div>

    <!-- KPI Cards -->
    <div class="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-8">
      <div v-for="(kpi, i) in kpiCards" :key="kpi.key" class="card animate-fade-in-up" :class="`stagger-${i+1}`">
        <div class="text-xs font-medium text-gray-500 uppercase tracking-wide">{{ kpi.label }}</div>
        <div v-if="loading" class="skeleton h-8 w-20 mt-2" />
        <div v-else class="text-2xl font-bold mt-1" :class="kpi.color">{{ kpi.value }}</div>
      </div>
    </div>

    <!-- Recent Activity Grid -->
    <div class="grid lg:grid-cols-3 gap-6">
      <!-- Recent Requests -->
      <div class="card">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-semibold text-gray-900">{{ t('dashboard.recent_requests') }}</h3>
          <router-link to="/maslak/requests" class="text-sm text-brand-600 hover:underline">View all</router-link>
        </div>
        <div v-if="loading" class="space-y-3">
          <div v-for="i in 3" :key="i" class="skeleton h-12 w-full" />
        </div>
        <div v-else-if="data?.recent_requests?.length" class="space-y-2">
          <router-link v-for="req in data.recent_requests" :key="req.name" :to="`/maslak/requests/${req.name}`"
            class="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors">
            <div>
              <div class="text-sm font-medium text-gray-900">{{ req.name }}</div>
              <div class="text-xs text-gray-500">{{ formatDate(req.request_date || req.modified) }}</div>
            </div>
            <span class="badge" :class="statusClasses(req.status).bg">
              <span class="w-1.5 h-1.5 rounded-full" :class="statusClasses(req.status).dot" />
              {{ req.status }}
            </span>
          </router-link>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_data') }}</div>
      </div>

      <!-- Recent Quotations -->
      <div class="card">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-semibold text-gray-900">{{ t('dashboard.recent_quotations') }}</h3>
          <router-link to="/maslak/quotations" class="text-sm text-brand-600 hover:underline">View all</router-link>
        </div>
        <div v-if="loading" class="space-y-3">
          <div v-for="i in 3" :key="i" class="skeleton h-12 w-full" />
        </div>
        <div v-else-if="data?.recent_quotations?.length" class="space-y-2">
          <router-link v-for="q in data.recent_quotations" :key="q.name" :to="`/maslak/quotations/${q.name}`"
            class="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors">
            <div>
              <div class="text-sm font-medium text-gray-900">{{ q.name }}</div>
              <div class="text-xs text-gray-500">{{ formatCurrency(q.grand_total) }}</div>
            </div>
            <span class="badge" :class="statusClasses(q.status).bg">
              <span class="w-1.5 h-1.5 rounded-full" :class="statusClasses(q.status).dot" />
              {{ q.status }}
            </span>
          </router-link>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_data') }}</div>
      </div>

      <!-- Recent Shipments -->
      <div class="card">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-semibold text-gray-900">{{ t('dashboard.recent_shipments') }}</h3>
          <router-link to="/maslak/shipments" class="text-sm text-brand-600 hover:underline">View all</router-link>
        </div>
        <div v-if="loading" class="space-y-3">
          <div v-for="i in 3" :key="i" class="skeleton h-12 w-full" />
        </div>
        <div v-else-if="data?.recent_shipments?.length" class="space-y-2">
          <router-link v-for="s in data.recent_shipments" :key="s.name" :to="`/maslak/shipments/${s.name}`"
            class="flex items-center justify-between p-3 rounded-lg hover:bg-gray-50 transition-colors">
            <div>
              <div class="text-sm font-medium text-gray-900">{{ s.name }}</div>
              <div class="text-xs text-gray-500">ETA: {{ s.eta || 'TBD' }}</div>
            </div>
            <span class="badge" :class="statusClasses(s.status).bg">
              <span class="w-1.5 h-1.5 rounded-full" :class="statusClasses(s.status).dot" />
              {{ s.status }}
            </span>
          </router-link>
        </div>
        <div v-else class="text-sm text-gray-400 text-center py-4">{{ t('common.no_data') }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from "vue";
import { useI18n } from "vue-i18n";
import { useAuth } from "@/composables/useAuth";
import { useDashboard } from "@/composables/useDashboard";
import { formatDate, formatCurrency, statusClasses } from "@/utils/helpers";

const { t } = useI18n();
const { client } = useAuth();
const { clientDashboard } = useDashboard();

onMounted(() => clientDashboard.fetch());

const loading = computed(() => clientDashboard.loading);
const data = computed(() => clientDashboard.data);

const kpiCards = computed(() => {
  const kpis = data.value?.kpis || {};
  return [
    { key: "requests", label: t('dashboard.total_requests'), value: kpis.total_requests || 0, color: "text-gray-900" },
    { key: "active", label: t('dashboard.active_requests'), value: kpis.active_requests || 0, color: "text-blue-600" },
    { key: "spent", label: t('dashboard.total_spent'), value: formatCurrency(kpis.total_spent), color: "text-green-600" },
    { key: "outstanding", label: t('dashboard.outstanding'), value: formatCurrency(kpis.outstanding), color: "text-orange-600" },
    { key: "shipments", label: t('dashboard.active_shipments'), value: kpis.active_shipments || 0, color: "text-purple-600" },
  ];
});
</script>
