<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { apiRequest } from '@/lib/api';
import type { ContractorAnalytics } from '@/types';

const analytics = ref<ContractorAnalytics | null>(null);
const error = ref('');

onMounted(async () => {
  try {
    analytics.value = await apiRequest<ContractorAnalytics>('/analytics/contractors');
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Unable to load contractor metrics';
  }
});
</script>

<template>
  <div class="space-y-6">
    <div>
      <h1 class="text-2xl font-bold text-slate-900">Contractor Performance & Repair Quality</h1>
      <p class="text-sm text-slate-600">Turnaround time, inspection pass rates, and CV surface improvement scores.</p>
    </div>

    <p v-if="error" role="alert" class="rounded-lg bg-rose-50 p-3 text-sm text-rose-800">{{ error }}</p>

    <div v-if="analytics" class="space-y-6">
      <div class="grid gap-4 sm:grid-cols-3">
        <div class="rounded-xl border border-slate-200 bg-white p-4">
          <p class="text-xs text-slate-500">Total Defects</p>
          <p class="mt-1 text-2xl font-bold">{{ analytics.total_reports }}</p>
        </div>
        <div class="rounded-xl border border-slate-200 bg-white p-4">
          <p class="text-xs text-slate-500">Average Severity</p>
          <p class="mt-1 text-2xl font-bold text-amber-700">{{ analytics.avg_severity }}</p>
        </div>
        <div class="rounded-xl border border-slate-200 bg-white p-4">
          <p class="text-xs text-slate-500">Verified Repairs</p>
          <p class="mt-1 text-2xl font-bold text-emerald-700">{{ analytics.verified_repairs }}</p>
        </div>
      </div>

      <div class="overflow-x-auto rounded-xl border border-slate-200 bg-white">
        <table class="min-w-full divide-y divide-slate-200 text-sm">
          <thead class="bg-slate-50 text-left text-xs font-semibold uppercase text-slate-600">
            <tr>
              <th class="px-4 py-3">Contractor</th>
              <th class="px-4 py-3">Assigned / Completed</th>
              <th class="px-4 py-3">Verification Pass Rate</th>
              <th class="px-4 py-3">Avg Turnaround</th>
              <th class="px-4 py-3">CV Improvement</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100">
            <tr v-for="c in analytics.contractors" :key="c.contractor_id">
              <td class="px-4 py-3 font-medium text-slate-900">{{ c.contractor_name }}</td>
              <td class="px-4 py-3">{{ c.total_assigned }} / {{ c.completed_jobs }}</td>
              <td class="px-4 py-3 font-semibold text-emerald-700">{{ c.verification_pass_rate }}%</td>
              <td class="px-4 py-3">{{ c.avg_turnaround_hours }} hrs</td>
              <td class="px-4 py-3">+{{ c.avg_surface_improvement }}%</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>
