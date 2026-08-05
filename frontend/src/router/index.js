import {
  createRouter,
  createWebHistory,
} from "vue-router";

import DashboardView from "../views/DashboardView.vue";
import LoginView from "../views/LoginView.vue";
import RegisterView from "../views/RegisterView.vue";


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
    name: "dashboard",
    component: DashboardView,
    meta: {
      requiresAuth: true,
    },
  },
];


const router = createRouter({
  history: createWebHistory(),
  routes,
});


router.beforeEach((to) => {
  const token = localStorage.getItem("access_token");

  if (to.meta.requiresAuth && !token) {
    return {
      name: "login",
    };
  }

  if (
    token &&
    (
      to.name === "login" ||
      to.name === "register"
    )
  ) {
    return {
      name: "dashboard",
    };
  }
});


export default router;