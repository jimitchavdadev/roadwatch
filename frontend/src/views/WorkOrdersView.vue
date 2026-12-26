<script setup lang="ts">
import { onMounted, ref } from 'vue';
import { apiRequest } from '@/lib/api';
import { getUser } from '@/lib/auth';
import type { AuthUser, RoadReport, WorkOrder } from '@/types';

const user = ref<AuthUser | null>(null);
const reports = ref<RoadReport[]>([]);
const contractors = ref<AuthUser[]>([]);
const workOrders = ref<WorkOrder[]>([]);
const selectedReportId = ref('');
const selectedContractorId = ref('');
const instructions = ref('Mill damaged asphalt perimeter, apply tack coat, and compact hot-mix patch.');
const repairNotes = ref<Record<string, string>>({});
const afterFiles = ref<Record<string, File>>({});
const error = ref('');
const busy = ref(false);

async function loadData() {
  error.value = '';
  try {
    const [reps, wos] = await Promise.all([
      apiRequest<RoadReport[]>('/reports'),
      apiRequest<WorkOrder[]>('/work-orders', { auth: true }),
    ]);
    reports.value = reps;
    workOrders.value = wos;
    if (reps.length > 0 && !selectedReportId.value) selectedReportId.value = reps[0].id;
    if (user.value && user.value.role !== 'CONTRACTOR') {
      contractors.value = await apiRequest<AuthUser[]>('/auth/contractors', { auth: true });
      if (contractors.value.length > 0 && !selectedContractorId.value) {
        selectedContractorId.value = contractors.value[0].id;
      }
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Unable to load dispatch workspace';
  }
}

async function assignOrder() {
  error.value = '';
  busy.value = true;
  try {
    await apiRequest('/work-orders', {
      method: 'POST',
      auth: true,
      body: JSON.stringify({
        report_id: selectedReportId.value,
        contractor_id: selectedContractorId.value,
        instructions: instructions.value,
      }),
    });
    await loadData();
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Assignment failed';
  } finally {
    busy.value = false;
  }
}

async function submitAfterPhoto(woId: string) {
  const file = afterFiles.value[woId];
  if (!file) {
    error.value = 'Attach an after-repair photo first.';
    return;
  }
  error.value = '';
  busy.value = true;
  try {
    const fd = new FormData();
    fd.append('repair_notes', repairNotes.value[woId] || 'Completed asphalt patch.');
    fd.append('after_photo', file);
    await apiRequest(`/work-orders/${woId}/complete`, { method: 'POST', auth: true, body: fd });
    await loadData();
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Evidence upload failed';
  } finally {
    busy.value = false;
  }
}

async function verifyOrder(woId: string, approved: boolean) {
  error.value = '';
  busy.value = true;
  try {
    await apiRequest(`/work-orders/${woId}/verify`, {
      method: 'POST',
      auth: true,
      body: JSON.stringify({ approved, notes: approved ? 'Surface flush' : 'Edge seal incomplete' }),
    });
    await loadData();
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Verification failed';
  } finally {
    busy.value = false;
  }
}

onMounted(() => {
  user.value = getUser();
  if (user.value && user.value.role !== 'CITIZEN') void loadData();
});
</script>

<template>
  <div v-if="!user || user.role === 'CITIZEN'" class="mx-auto max-w-md rounded-2xl border border-slate-200 bg-white p-8 text-center">
    <h1 class="text-xl font-bold text-slate-900">Inspector & Contractor Workspace</h1>
    <p class="mt-2 text-sm text-slate-600">Sign in to dispatch repair crews, upload after-repair evidence, or verify completed patches.</p>
    <router-link to="/login" class="mt-4 inline-block rounded-lg bg-slate-900 px-4 py-2 text-sm font-semibold text-white">
      Sign In
    </router-link>
  </div>

  <div v-else class="space-y-6">
    <h1 class="text-2xl font-bold text-slate-900">Repair Work Orders & Before/After Verification</h1>
    <p v-if="error" role="alert" class="rounded-lg bg-rose-50 px-4 py-2 text-sm text-rose-800">{{ error }}</p>

    <form v-if="user.role !== 'CONTRACTOR'" @submit.prevent="assignOrder" class="grid gap-3 rounded-xl border border-slate-200 bg-white p-4 md:grid-cols-4">
      <select aria-label="Target road report" v-model="selectedReportId" class="rounded-lg border border-slate-300 px-3 py-2 text-sm">
        <option v-for="r in reports" :key="r.id" :value="r.id">{{ r.code }} · {{ r.title }}</option>
      </select>
      <select aria-label="Assigned contractor" v-model="selectedContractorId" class="rounded-lg border border-slate-300 px-3 py-2 text-sm">
        <option v-for="c in contractors" :key="c.id" :value="c.id">{{ c.company_name || c.full_name }}</option>
      </select>
      <input aria-label="Repair instructions" v-model="instructions" required class="rounded-lg border border-slate-300 px-3 py-2 text-sm" />
      <button type="submit" :disabled="busy" class="rounded-lg bg-amber-500 px-4 py-2 text-sm font-bold text-slate-950 disabled:opacity-60">Dispatch Repair</button>
    </form>

    <div class="grid gap-4 md:grid-cols-2">
      <article v-for="wo in workOrders" :key="wo.id" class="rounded-xl border border-slate-200 bg-white p-5 space-y-3">
        <div class="flex items-center justify-between">
          <span class="font-mono text-xs font-bold text-amber-800">{{ wo.report_code }}</span>
          <span class="rounded-full bg-slate-100 px-2.5 py-0.5 text-xs font-semibold">{{ wo.status }}</span>
        </div>
        <h2 class="font-semibold text-slate-900">{{ wo.report_title }}</h2>
        <p class="text-xs text-slate-600">Contractor: {{ wo.contractor_name }}</p>
        <p class="text-sm text-slate-700 bg-slate-50 rounded p-2.5">{{ wo.instructions }}</p>

        <div class="grid grid-cols-2 gap-2">
          <div>
            <p class="text-[11px] font-semibold text-slate-500 mb-1">Before</p>
            <img v-if="wo.before_url" :src="wo.before_url" alt="Before repair" class="h-28 w-full object-cover rounded border" />
          </div>
          <div>
            <p class="text-[11px] font-semibold text-slate-500 mb-1">After</p>
            <img v-if="wo.after_url" :src="wo.after_url" alt="After repair" class="h-28 w-full object-cover rounded border" />
            <div v-else class="h-28 rounded border border-dashed flex items-center justify-center text-xs text-slate-400">Pending</div>
          </div>
        </div>

        <p v-if="wo.quality_delta_score !== null && wo.quality_delta_score !== undefined" class="text-xs font-semibold text-emerald-700">
          CV Surface Improvement Score: {{ wo.quality_delta_score }}%
        </p>

        <div v-if="user.role === 'CONTRACTOR' && wo.status === 'ASSIGNED'" class="space-y-2 border-t pt-2">
          <input aria-label="Repair notes" v-model="repairNotes[wo.id]" placeholder="Repair notes" class="w-full rounded border px-3 py-1.5 text-sm" />
          <input aria-label="After-repair photo" type="file" accept="image/*" @change="(e) => { const f = (e.target as HTMLInputElement).files?.[0]; if (f) afterFiles[wo.id] = f; }" class="text-xs" />
          <button type="button" :disabled="busy" @click="submitAfterPhoto(wo.id)" class="rounded bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-60">Submit After Evidence</button>
        </div>

        <div v-if="user.role !== 'CONTRACTOR' && wo.status === 'REPAIRED'" class="flex gap-2 border-t pt-2">
          <button type="button" :disabled="busy" @click="verifyOrder(wo.id, true)" class="rounded bg-emerald-700 px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-60">Verify Pass</button>
          <button type="button" :disabled="busy" @click="verifyOrder(wo.id, false)" class="rounded bg-rose-700 px-3 py-1.5 text-xs font-semibold text-white disabled:opacity-60">Request Rework</button>
        </div>
      </article>
    </div>
  </div>
</template>
