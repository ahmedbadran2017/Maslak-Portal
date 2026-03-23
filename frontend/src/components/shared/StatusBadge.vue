<template>
  <span class="badge" :class="classes.bg">
    <span class="w-1.5 h-1.5 rounded-full" :class="classes.dot" />
    {{ label || status }}
  </span>
</template>

<script setup>
import { computed } from "vue";
import { statusClasses } from "@/utils/helpers";

const props = defineProps({
  status: { type: String, default: "" },
  label: { type: String, default: "" },
});

const classes = computed(() => statusClasses(props.status));
</script>
