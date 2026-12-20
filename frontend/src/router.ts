import { createRouter, createWebHistory } from 'vue-router';
import HeatmapView from './views/HeatmapView.vue';
import SubmitView from './views/SubmitView.vue';
import WorkOrdersView from './views/WorkOrdersView.vue';
import ContractorsView from './views/ContractorsView.vue';
import LoginView from './views/LoginView.vue';

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: HeatmapView },
    { path: '/submit', component: SubmitView },
    { path: '/work-orders', component: WorkOrdersView },
    { path: '/contractors', component: ContractorsView },
    { path: '/login', component: LoginView },
  ],
});
