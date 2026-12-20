<script setup lang="ts">
import { onMounted, ref } from 'vue';
import HeatmapMap from '@/components/HeatmapMap.vue';
import SeverityPill from '@/components/SeverityPill.vue';
import { apiRequest } from '@/lib/api';
import type { HeatmapCell, RoadReport } from '@/types';

const reports = ref<RoadReport[]>([]);
const cells = ref<HeatmapCell[]>([]);
const loading = ref(true);
const error = ref('');

async function loadBoard() {
  loading.value = true;
  error.value = '';
  try {
    const [repList, heat] = await Promise.all([
      apiRequest<RoadReport[]>('/reports'),
      apiRequest<{ cells: HeatmapCell[] }>('/reports/heatmap'),
    ]);
    reports.value = repList;
    cells.value = heat.cells;
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Unable to load GIS defects';
  } finally {
    loading.value = false;
  }
}

onMounted(loadBoard);
</script>

<template>
  <div class="space-y-6">
    <section class="rounded-2xl bg-slate-900 p-6 text-white flex flex-wrap items-center justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold">RoadWatch GIS Defect Intelligence</h1>
        <p class="mt-1 text-sm text-slate-300">
          AI-scored pothole & pavement detections clustered by PostGIS spatial grid.
        </p>
      </div>
      <router-link
        to="/submit"
        class="rounded-lg bg-amber-500 px-4 py-2 text-sm font-bold text-slate-950 hover:bg-amber-400"
      >
        + Upload Road Defect
      </router-link>
    </section>

    <p v-if="error" role="alert" class="rounded-lg bg-rose-50 p-3 text-sm text-rose-800">{{ error }}</p>

    <HeatmapMap :reports="reports" :cells="cells" />

    <section class="space-y-3">
      <h2 class="text-lg font-semibold text-slate-900">Prioritized Defects ({{ reports.length }})</h2>
      <p v-if="loading" class="text-sm text-slate-500">Loading road defect detections…</p>
      <div v-else class="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="rep in reports"
          :key="rep.id"
          class="rounded-xl border border-slate-200 bg-white overflow-hidden shadow-xs flex flex-col"
        >
          <img
            v-if="rep.annotated_url || rep.media_url"
            :src="rep.annotated_url || rep.media_url || ''"
            :alt="`Annotated detection for ${rep.title}`"
            class="h-44 w-full object-cover bg-slate-100"
          />
          <div class="p-4 space-y-2 flex-1 flex flex-col justify-between">
            <div>
              <div class="flex items-center justify-between gap-2">
                <span class="font-mono text-xs font-bold text-amber-800">{{ rep.code }}</span>
                <SeverityPill :score="rep.severity_score" />
              </div>
              <h3 class="mt-2 font-semibold text-slate-900">{{ rep.title }}</h3>
              <p class="text-xs text-slate-600">{{ rep.road_name }} · {{ rep.road_class }}</p>
            </div>
            <div class="pt-2 border-t border-slate-100 flex items-center justify-between text-xs text-slate-600">
              <span>{{ rep.defect_type }} ({{ Math.round(rep.confidence * 100) }}% conf)</span>
              <span class="font-semibold text-slate-800">{{ rep.status }}</span>
            </div>
          </div>
        </article>
      </div>
    </section>
  </div>
</template>
