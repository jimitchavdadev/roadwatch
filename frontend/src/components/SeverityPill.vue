<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps<{ score: number }>();

const badgeClass = computed(() => {
  if (props.score >= 70) return 'bg-rose-600 text-white';
  if (props.score >= 45) return 'bg-amber-500 text-slate-950';
  return 'bg-emerald-100 text-emerald-900';
});

const label = computed(() => {
  if (props.score >= 70) return 'CRITICAL';
  if (props.score >= 45) return 'HIGH';
  return 'MODERATE';
});
</script>

<template>
  <span :class="['inline-flex items-center gap-1 rounded px-2 py-0.5 text-xs font-bold', badgeClass]">
    {{ label }} · {{ score.toFixed(1) }}
  </span>
</template>
