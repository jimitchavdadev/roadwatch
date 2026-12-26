<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { clearAuth, getUser } from './lib/auth';

const route = useRoute();
const router = useRouter();
const user = ref(getUser());

watch(
  () => route.fullPath,
  () => {
    user.value = getUser();
  },
);

const isLoggedIn = computed(() => Boolean(user.value));

function logout() {
  clearAuth();
  user.value = null;
  void router.push('/login');
}
</script>

<template>
  <div class="min-h-screen flex flex-col">
    <header class="border-b border-slate-200 bg-white">
      <div class="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 py-3 sm:px-6">
        <router-link to="/" class="font-bold text-lg text-slate-900">
          RoadWatch <span class="text-amber-600">GIS</span>
        </router-link>
        <nav aria-label="Main" class="flex flex-wrap items-center gap-1.5 text-sm">
          <router-link to="/" class="rounded px-3 py-1.5 hover:bg-slate-100">Heatmap</router-link>
          <router-link to="/submit" class="rounded px-3 py-1.5 hover:bg-slate-100">Report Defect</router-link>
          <router-link to="/work-orders" class="rounded px-3 py-1.5 hover:bg-slate-100">Work Orders</router-link>
          <router-link to="/contractors" class="rounded px-3 py-1.5 hover:bg-slate-100">Contractors</router-link>
          <button
            v-if="isLoggedIn"
            type="button"
            @click="logout"
            class="ml-2 rounded border border-slate-300 px-3 py-1 text-xs font-medium"
          >
            Sign Out ({{ user?.role }})
          </button>
          <router-link
            v-else
            to="/login"
            class="ml-2 rounded bg-slate-900 px-3 py-1.5 text-xs font-semibold text-white"
          >
            Staff Sign In
          </router-link>
        </nav>
      </div>
    </header>

    <main class="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6">
      <router-view />
    </main>
  </div>
</template>
