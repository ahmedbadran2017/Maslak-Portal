<template>
  <div class="card p-0 overflow-hidden">
    <!-- Header -->
    <div class="px-6 py-4 border-b border-gray-100 flex items-center justify-between gap-4">
      <h3 class="font-semibold text-gray-900">{{ title }}</h3>
      <div class="flex items-center gap-3">
        <input v-if="searchable" v-model="searchQuery" type="text" :placeholder="t('common.search')"
          class="input-field w-48 text-sm" @input="$emit('search', searchQuery)" />
        <slot name="actions" />
      </div>
    </div>

    <!-- Table -->
    <div class="overflow-x-auto">
      <table class="w-full">
        <thead>
          <tr class="bg-gray-50 border-b border-gray-100">
            <th v-for="col in columns" :key="col.key"
              class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
              {{ col.label }}
            </th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-50">
          <tr v-if="loading" v-for="i in 5" :key="i">
            <td v-for="col in columns" :key="col.key" class="px-6 py-4">
              <div class="skeleton h-4 w-full" />
            </td>
          </tr>
          <tr v-else-if="!rows?.length">
            <td :colspan="columns.length" class="px-6 py-12 text-center text-sm text-gray-400">
              {{ t('common.no_data') }}
            </td>
          </tr>
          <tr v-else v-for="row in rows" :key="row.name" class="hover:bg-gray-50/50 transition-colors cursor-pointer"
            @click="$emit('row-click', row)">
            <td v-for="col in columns" :key="col.key" class="px-6 py-4 text-sm">
              <slot :name="`cell-${col.key}`" :row="row" :value="row[col.key]">
                {{ row[col.key] }}
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Pagination -->
    <div v-if="total > pageSize" class="px-6 py-3 border-t border-gray-100 flex items-center justify-between">
      <span class="text-sm text-gray-500">{{ total }} records</span>
      <div class="flex items-center gap-2">
        <button @click="$emit('page-change', page - 1)" :disabled="page <= 1" class="btn-ghost text-sm px-3 py-1.5">{{ t('common.previous') }}</button>
        <span class="text-sm text-gray-600">Page {{ page }}</span>
        <button @click="$emit('page-change', page + 1)" :disabled="page * pageSize >= total" class="btn-ghost text-sm px-3 py-1.5">{{ t('common.next') }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useI18n } from "vue-i18n";

const { t } = useI18n();
const searchQuery = ref("");

defineProps({
  title: { type: String, default: "" },
  columns: { type: Array, default: () => [] },
  rows: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  searchable: { type: Boolean, default: true },
  total: { type: Number, default: 0 },
  page: { type: Number, default: 1 },
  pageSize: { type: Number, default: 20 },
});

defineEmits(["row-click", "search", "page-change"]);
</script>
