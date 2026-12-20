<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { apiRequest } from '@/lib/api';
import { saveAuth } from '@/lib/auth';
import type { AuthUser } from '@/types';

const router = useRouter();
const email = ref('inspector@roadwatch.gov');
const password = ref('RoadWatch!2026');
const error = ref('');

async function signIn(targetEmail: string, targetPass: string) {
  error.value = '';
  try {
    const res = await apiRequest<{ access_token: string; user: AuthUser }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email: targetEmail, password: targetPass }),
    });
    saveAuth(res.access_token, res.user);
    await router.push('/work-orders');
  } catch (err) {
    error.value = err instanceof Error ? err.message : 'Login failed';
  }
}
</script>

<template>
  <div class="mx-auto max-w-md rounded-2xl border border-slate-200 bg-white p-8 space-y-5">
    <h1 class="text-2xl font-bold text-slate-900">RoadWatch Sign In</h1>
    <form @submit.prevent="signIn(email, password)" class="space-y-4">
      <div>
        <label for="rw-email" class="block text-sm font-medium text-slate-700">Email</label>
        <input id="rw-email" v-model="email" type="email" required class="mt-1 w-full rounded-lg border px-3 py-2 text-sm" />
      </div>
      <div>
        <label for="rw-pass" class="block text-sm font-medium text-slate-700">Password</label>
        <input id="rw-pass" v-model="password" type="password" required class="mt-1 w-full rounded-lg border px-3 py-2 text-sm" />
      </div>
      <p v-if="error" role="alert" class="rounded bg-rose-50 px-3 py-2 text-sm text-rose-700">{{ error }}</p>
      <button type="submit" class="w-full rounded-lg bg-slate-900 py-2.5 text-sm font-semibold text-white">Sign In</button>
    </form>
    <div class="border-t pt-4 space-y-2">
      <p class="text-xs font-semibold uppercase text-slate-500">Seeded Accounts</p>
      <button type="button" @click="signIn('inspector@roadwatch.gov', 'RoadWatch!2026')" class="w-full rounded border px-3 py-2 text-left text-xs hover:bg-slate-50">
        Lead Inspector · inspector@roadwatch.gov
      </button>
      <button type="button" @click="signIn('contractor.pave@roadwatch.gov', 'RoadWatch!2026')" class="w-full rounded border px-3 py-2 text-left text-xs hover:bg-slate-50">
        MetroPave Contractor · contractor.pave@roadwatch.gov
      </button>
    </div>
  </div>
</template>
