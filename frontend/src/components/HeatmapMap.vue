<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import type { HeatmapCell, RoadReport } from '@/types';

const props = defineProps<{
  reports: RoadReport[];
  cells: HeatmapCell[];
}>();

const container = ref<HTMLDivElement | null>(null);
const fallback = ref(false);
let map: maplibregl.Map | null = null;
let markers: maplibregl.Marker[] = [];

function plotPoints() {
  if (!map) return;
  for (const m of markers) m.remove();
  markers = [];

  for (const cell of props.cells) {
    const color = cell.max_severity >= 70 ? '#dc2626' : cell.max_severity >= 45 ? '#d97706' : '#0d9488';
    const marker = new maplibregl.Marker({ color })
      .setLngLat([cell.lng, cell.lat])
      .setPopup(
        new maplibregl.Popup({ offset: 16 }).setHTML(
          `<strong>${cell.defect_count} defect(s)</strong><br/>Max Severity: ${cell.max_severity}`,
        ),
      )
      .addTo(map);
    markers.push(marker);
  }
}

onMounted(() => {
  if (!container.value) return;
  try {
    map = new maplibregl.Map({
      container: container.value,
      style: {
        version: 8,
        sources: {
          osm: {
            type: 'raster',
            tiles: ['https://tile.openstreetmap.org/{z}/{x}/{y}.png'],
            tileSize: 256,
          },
        },
        layers: [{ id: 'osm', type: 'raster', source: 'osm' }],
      },
      center: [-122.415, 37.768],
      zoom: 12,
    });
    plotPoints();
  } catch {
    fallback.value = true;
  }
});

watch(() => [props.cells, props.reports], plotPoints, { deep: true });
onBeforeUnmount(() => map?.remove());
</script>

<template>
  <div v-if="fallback" class="rounded-xl border border-slate-200 bg-slate-100 p-4 text-sm text-slate-600">
    GIS Heatmap ready ({{ cells.length }} spatial clusters across {{ reports.length }} defects).
  </div>
  <div
    v-else
    ref="container"
    aria-label="RoadWatch GIS Defect Heatmap"
    class="h-80 w-full overflow-hidden rounded-xl border border-slate-200"
  />
</template>
