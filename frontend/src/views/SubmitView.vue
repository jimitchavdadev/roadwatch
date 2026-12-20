<script setup lang="ts">
import { ref } from 'vue';
import { apiRequest } from '@/lib/api';
import SeverityPill from '@/components/SeverityPill.vue';
import type { RoadReport } from '@/types';

const title = ref('');
const description = ref('');
const roadName = ref('');
const roadClass = ref('ARTERIAL');
const latitude = ref(37.765);
const longitude = ref(-122.418);
const file = ref<File | null>(null);
const submitting = ref(false);
const error = ref('');
const result = ref<RoadReport | null>(null);

function handleFile(event: Event) {
  const input = event.target as HTMLInputElement;
  file.value = input.files?.[0] ?? null;
}

async function submitReport() {
  if (!file.value) {
    error.value = 'Please select a road photo or dashcam video.';
    return;
  }
  submitting.value = true;
  error.value = '';
  try {
    const fd = new FormData();
    fd.append('title', title.value);
    fd.append('description', description.value);
    fd.append('road_name', roadName.value);
    fd.append('road_class', roadClass.value);
    fd.append('latitude', String(latitude.value));
    fd.append('longitude', String(longitude.value));
    fd.append('media', file.value);
    result.value = await apiRequest<RoadReport>('/reports', { method: 'POST', body: fd });
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Upload failed';
  } finally {
    submitting.value = false;
  }
}
</script>

<template>
  <div class="mx-auto max-w-2xl space-y-6">
    <div>
      <h1 class="text-2xl font-bold text-slate-900">Report Road Defect (Photo / Video AI)</h1>
      <p class="mt-1 text-sm text-slate-600">
        Upload pavement imagery or video. OpenCV + PyTorch scores defect severity and plots bounding boxes automatically.
      </p>
    </div>

    <div v-if="result" class="rounded-2xl border border-emerald-200 bg-white p-6 space-y-4">
      <div class="flex items-center justify-between">
        <span class="font-mono text-sm font-bold text-amber-800">{{ result.code }}</span>
        <SeverityPill :score="result.severity_score" />
      </div>
      <h2 class="text-xl font-bold text-slate-900">Defect Detected: {{ result.defect_type }}</h2>
      <p class="text-sm text-slate-600">
        Confidence {{ Math.round(result.confidence * 100) }}% · {{ result.detected_count }} region(s) localized.
      </p>
      <img
        v-if="result.annotated_url"
        :src="result.annotated_url"
        alt="Annotated AI defect detection"
        class="w-full max-h-72 object-contain rounded-lg border border-slate-200 bg-slate-100"
      />
      <div class="flex gap-3">
        <router-link to="/" class="rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white">
          View GIS Heatmap
        </router-link>
        <button
          type="button"
          @click="result = null"
          class="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700"
        >
          Upload Another
        </button>
      </div>
    </div>

    <form v-else @submit.prevent="submitReport" class="space-y-4 rounded-2xl border border-slate-200 bg-white p-6">
      <div>
        <label for="rw-title" class="block text-sm font-medium text-slate-700">Defect Summary</label>
        <input id="rw-title" v-model="title" required minlength="4" class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
      </div>
      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label for="rw-road" class="block text-sm font-medium text-slate-700">Road / Corridor</label>
          <input id="rw-road" v-model="roadName" required minlength="3" class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        </div>
        <div>
          <label for="rw-class" class="block text-sm font-medium text-slate-700">Road Class</label>
          <select id="rw-class" v-model="roadClass" class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm">
            <option value="HIGHWAY">Highway / Ramp</option>
            <option value="ARTERIAL">Major Arterial</option>
            <option value="LOCAL">Local Street</option>
          </select>
        </div>
      </div>
      <div>
        <label for="rw-desc" class="block text-sm font-medium text-slate-700">Description</label>
        <textarea id="rw-desc" v-model="description" required minlength="6" rows="3" class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
      </div>
      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label for="rw-lat" class="block text-xs font-medium text-slate-600">Latitude</label>
          <input id="rw-lat" v-model.number="latitude" type="number" step="any" required class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        </div>
        <div>
          <label for="rw-lng" class="block text-xs font-medium text-slate-600">Longitude</label>
          <input id="rw-lng" v-model.number="longitude" type="number" step="any" required class="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        </div>
      </div>
      <div>
        <label for="rw-file" class="block text-sm font-medium text-slate-700">Pavement Photo or Video</label>
        <input id="rw-file" type="file" accept="image/*,video/*" required @change="handleFile" class="mt-1 block w-full text-sm" />
      </div>
      <p v-if="error" role="alert" class="rounded-lg bg-rose-50 px-3 py-2 text-sm text-rose-700">{{ error }}</p>
      <button type="submit" :disabled="submitting" class="w-full rounded-lg bg-amber-500 px-4 py-2.5 text-sm font-bold text-slate-950 hover:bg-amber-400 disabled:opacity-50">
        {{ submitting ? 'Running OpenCV + PyTorch Analysis…' : 'Submit & Analyze Defect' }}
      </button>
    </form>
  </div>
</template>
