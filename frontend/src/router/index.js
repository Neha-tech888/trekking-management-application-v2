import {
  createRouter,
  createWebHistory,
} from "vue-router";

import AdminDashboardView from "../views/AdminDashboardView.vue";
import AdminStaffView from "../views/AdminStaffView.vue";
import AdminTreksView from "../views/AdminTreksView.vue";
import LoginView from "../views/LoginView.vue";
import RegisterView from "../views/RegisterView.vue";
import StaffDashboardView from "../views/StaffDashboardView.vue";
import TrekkerDashboardView from "../views/TrekkerDashboardView.vue";


function getSavedUser() {
  const savedUser =
    localStorage.getItem("current_user");

  if (!savedUser) {
    return null;
  }

  try {
    return JSON.parse(savedUser);
  } catch {
    return null;
  }
}


function getRoleHome(role) {
  if (role === "admin") {
    return "/admin/dashboard";
  }

  if (role === "staff") {
    return "/staff/dashboard";
  }

  return "/trekker/dashboard";
}


const routes = [
  {
    path: "/",
    redirect: "/login",
  },
  {
    path: "/login",
    name: "login",
    component: LoginView,
  },
  {
    path: "/register",
    name: "register",
    component: RegisterView,
  },
  {
    path: "/dashboard",
    redirect: () => {
      const user = getSavedUser();

      return getRoleHome(user?.role);
    },
  },
  {
    path: "/admin/dashboard",
    name: "admin-dashboard",
    component: AdminDashboardView,
    meta: {
      requiresAuth: true,
      roles: ["admin"],
    },
  },
  {
    path: "/admin/staff",
    name: "admin-staff",
    component: AdminStaffView,
    meta: {
      requiresAuth: true,
      roles: ["admin"],
    },
  },
  {
    path: "/admin/treks",
    name: "admin-treks",
    component: AdminTreksView,
    meta: {
      requiresAuth: true,
      roles: ["admin"],
    },
  },
  {
    path: "/staff/dashboard",
    name: "staff-dashboard",
    component: StaffDashboardView,
    meta: {
      requiresAuth: true,
      roles: ["staff"],
    },
  },
  {
    path: "/trekker/dashboard",
    name: "trekker-dashboard",
    component: TrekkerDashboardView,
    meta: {
      requiresAuth: true,
      roles: ["trekker"],
    },
  },
];


const router = createRouter({
  history: createWebHistory(),
  routes,
});


router.beforeEach((to) => {
  const token =
    localStorage.getItem("access_token");

  const user = getSavedUser();

  if (
    to.meta.requiresAuth &&
    (!token || !user)
  ) {
    return {
      name: "login",
    };
  }

  if (
    token &&
    user &&
    (
      to.name === "login" ||
      to.name === "register"
    )
  ) {
    return getRoleHome(user.role);
  }

  if (
    to.meta.roles &&
    !to.meta.roles.includes(user?.role)
  ) {
    return getRoleHome(user?.role);
  }
});


export default router;