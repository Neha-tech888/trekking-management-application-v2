import { createRouter, createWebHistory } from "vue-router";

import AdminBookingsView from "../views/AdminBookingsView.vue";
import AdminDashboardView from "../views/AdminDashboardView.vue";
import AdminReportView from "../views/AdminReportView.vue";
import AdminStaffView from "../views/AdminStaffView.vue";
import AdminTreksView from "../views/AdminTreksView.vue";
import AdminUsersView from "../views/AdminUsersView.vue";
import BookingConfirmationView from "../views/BookingConfirmationView.vue";
import LoginView from "../views/LoginView.vue";
import MyBookingsView from "../views/MyBookingsView.vue";
import NotFoundView from "../views/NotFoundView.vue";
import NotificationView from "../views/NotificationView.vue";
import RegisterView from "../views/RegisterView.vue";
import StaffDashboardView from "../views/StaffDashboardView.vue";
import TrekDetailsView from "../views/TrekDetailsView.vue";
import TrekkerDashboardView from "../views/TrekkerDashboardView.vue";
import TrekkerProfileView from "../views/TrekkerProfileView.vue";

function getSavedUser() {
  const savedUser = localStorage.getItem("current_user");
  if (!savedUser) return null;
  try {
    return JSON.parse(savedUser);
  } catch {
    return null;
  }
}

function getRoleHome(role) {
  if (role === "admin") return "/admin/dashboard";
  if (role === "staff") return "/staff/dashboard";
  return "/trekker/dashboard";
}

const routes = [
  { path: "/", redirect: "/login" },
  { path: "/login", name: "login", component: LoginView },
  { path: "/register", name: "register", component: RegisterView },
  {
    path: "/dashboard",
    redirect: () => getRoleHome(getSavedUser()?.role),
  },

  {
    path: "/admin/dashboard",
    name: "admin-dashboard",
    component: AdminDashboardView,
    meta: { requiresAuth: true, roles: ["admin"] },
  },
  {
    path: "/admin/staff",
    name: "admin-staff",
    component: AdminStaffView,
    meta: { requiresAuth: true, roles: ["admin"] },
  },
  {
    path: "/admin/treks",
    name: "admin-treks",
    component: AdminTreksView,
    meta: { requiresAuth: true, roles: ["admin"] },
  },
  {
    path: "/admin/users",
    name: "admin-users",
    component: AdminUsersView,
    meta: { requiresAuth: true, roles: ["admin"] },
  },
  {
    path: "/admin/bookings",
    name: "admin-bookings",
    component: AdminBookingsView,
    meta: { requiresAuth: true, roles: ["admin"] },
  },
  {
    path: "/admin/reports",
    name: "admin-reports",
    component: AdminReportView,
    meta: { requiresAuth: true, roles: ["admin"] },
  },

  {
    path: "/staff/dashboard",
    name: "staff-dashboard",
    component: StaffDashboardView,
    meta: { requiresAuth: true, roles: ["staff"] },
  },

  {
    path: "/trekker/dashboard",
    name: "trekker-dashboard",
    component: TrekkerDashboardView,
    meta: { requiresAuth: true, roles: ["trekker"] },
  },
  {
    path: "/trekker/profile",
    name: "trekker-profile",
    component: TrekkerProfileView,
    meta: { requiresAuth: true, roles: ["trekker"] },
  },
  {
    path: "/trekker/trek/:id",
    name: "trek-details",
    component: TrekDetailsView,
    meta: { requiresAuth: true, roles: ["trekker"] },
  },
  {
    path: "/trekker/booking-confirmation",
    name: "booking-confirmation",
    component: BookingConfirmationView,
    meta: { requiresAuth: true, roles: ["trekker"] },
  },
  {
    path: "/trekker/bookings",
    name: "trekker-bookings",
    component: MyBookingsView,
    meta: { requiresAuth: true, roles: ["trekker"] },
  },
  {
    path: "/trekker/notifications",
    name: "trekker-notifications",
    component: NotificationView,
    meta: { requiresAuth: true, roles: ["trekker"] },
  },

  { path: "/:pathMatch(.*)*", name: "not-found", component: NotFoundView },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to) => {
  const token = localStorage.getItem("access_token");
  const user = getSavedUser();

  if (to.meta.requiresAuth && (!token || !user)) {
    return { name: "login" };
  }

  if (token && user && (to.name === "login" || to.name === "register")) {
    return getRoleHome(user.role);
  }

  if (to.meta.roles && !to.meta.roles.includes(user?.role)) {
    return getRoleHome(user?.role);
  }

  return true;
});

export default router;
