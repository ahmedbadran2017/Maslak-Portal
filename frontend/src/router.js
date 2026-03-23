import { createRouter, createWebHistory } from "vue-router";
import { useAuth } from "@/composables/useAuth";

// Eagerly load layout
import ClientLayout from "@/components/layout/ClientLayout.vue";

// Lazy load pages
const Login = () => import("@/pages/auth/Login.vue");
const ForgotPassword = () => import("@/pages/auth/ForgotPassword.vue");

// Client pages
const ClientDashboard = () => import("@/pages/client/ClientDashboard.vue");
const ClientRequests = () => import("@/pages/client/ClientRequests.vue");
const ClientRequestDetail = () => import("@/pages/client/ClientRequestDetail.vue");
const ClientQuotations = () => import("@/pages/client/ClientQuotations.vue");
const ClientQuotationDetail = () => import("@/pages/client/ClientQuotationDetail.vue");
const ClientInvoices = () => import("@/pages/client/ClientInvoices.vue");
const ClientInvoiceDetail = () => import("@/pages/client/ClientInvoiceDetail.vue");
const ClientShipments = () => import("@/pages/client/ClientShipments.vue");
const ClientShipmentDetail = () => import("@/pages/client/ClientShipmentDetail.vue");
const ClientSettings = () => import("@/pages/client/ClientSettings.vue");

// Admin pages
const AdminLayout = () => import("@/components/layout/AdminLayout.vue");
const AdminDashboard = () => import("@/pages/admin/AdminDashboard.vue");
const AdminClients = () => import("@/pages/admin/AdminClients.vue");
const AdminClientDetail = () => import("@/pages/admin/AdminClientDetail.vue");
const AdminRequests = () => import("@/pages/admin/AdminRequests.vue");
const AdminRequestDetail = () => import("@/pages/admin/AdminRequestDetail.vue");
const AdminQuotations = () => import("@/pages/admin/AdminQuotations.vue");
const AdminQuotationDetail = () => import("@/pages/admin/AdminQuotationDetail.vue");
const AdminInvoices = () => import("@/pages/admin/AdminInvoices.vue");
const AdminInvoiceDetail = () => import("@/pages/admin/AdminInvoiceDetail.vue");
const AdminShipments = () => import("@/pages/admin/AdminShipments.vue");
const AdminShipmentDetail = () => import("@/pages/admin/AdminShipmentDetail.vue");

const routes = [
  // Auth pages
  {
    path: "/maslak",
    redirect: "/maslak/login",
  },
  {
    path: "/maslak/login",
    name: "Login",
    component: Login,
    meta: { guest: true },
  },
  {
    path: "/maslak/forgot-password",
    name: "ForgotPassword",
    component: ForgotPassword,
    meta: { guest: true },
  },

  // Admin portal (must be before client routes)
  {
    path: "/maslak/admin",
    component: AdminLayout,
    meta: { requiresAuth: true, requiresInternal: true },
    children: [
      { path: "", redirect: "/maslak/admin/dashboard" },
      { path: "dashboard", name: "AdminDashboard", component: AdminDashboard },
      { path: "clients", name: "AdminClients", component: AdminClients },
      { path: "clients/:name", name: "AdminClientDetail", component: AdminClientDetail, props: true },
      { path: "requests", name: "AdminRequests", component: AdminRequests },
      { path: "requests/:name", name: "AdminRequestDetail", component: AdminRequestDetail, props: true },
      { path: "quotations", name: "AdminQuotations", component: AdminQuotations },
      { path: "quotations/:name", name: "AdminQuotationDetail", component: AdminQuotationDetail, props: true },
      { path: "invoices", name: "AdminInvoices", component: AdminInvoices },
      { path: "invoices/:name", name: "AdminInvoiceDetail", component: AdminInvoiceDetail, props: true },
      { path: "shipments", name: "AdminShipments", component: AdminShipments },
      { path: "shipments/:name", name: "AdminShipmentDetail", component: AdminShipmentDetail, props: true },
    ],
  },

  // Client portal
  {
    path: "/maslak",
    component: ClientLayout,
    meta: { requiresAuth: true },
    children: [
      { path: "dashboard", name: "ClientDashboard", component: ClientDashboard },
      { path: "requests", name: "ClientRequests", component: ClientRequests },
      { path: "requests/:name", name: "ClientRequestDetail", component: ClientRequestDetail, props: true },
      { path: "quotations", name: "ClientQuotations", component: ClientQuotations },
      { path: "quotations/:name", name: "ClientQuotationDetail", component: ClientQuotationDetail, props: true },
      { path: "invoices", name: "ClientInvoices", component: ClientInvoices },
      { path: "invoices/:name", name: "ClientInvoiceDetail", component: ClientInvoiceDetail, props: true },
      { path: "shipments", name: "ClientShipments", component: ClientShipments },
      { path: "shipments/:name", name: "ClientShipmentDetail", component: ClientShipmentDetail, props: true },
      { path: "settings", name: "ClientSettings", component: ClientSettings },
    ],
  },

  // Catch-all
  {
    path: "/maslak/:pathMatch(.*)*",
    redirect: "/maslak/dashboard",
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Auth guard
router.beforeEach(async (to, from, next) => {
  const { init, isLoggedIn, isInternal } = useAuth();

  await init();

  if (to.meta.requiresAuth && !isLoggedIn.value) {
    next({ name: "Login", query: { redirect: to.fullPath } });
  } else if (to.meta.requiresInternal && !isInternal.value) {
    next({ name: "ClientDashboard" });
  } else if (to.meta.guest && isLoggedIn.value && to.name !== "Login") {
    next({ name: isInternal.value ? "AdminDashboard" : "ClientDashboard" });
  } else if (to.meta.guest && isLoggedIn.value && to.name === "Login") {
    next({ name: isInternal.value ? "AdminDashboard" : "ClientDashboard" });
  } else {
    next();
  }
});

export default router;
