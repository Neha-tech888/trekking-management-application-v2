<template>
  <div class="auth-page">
    <div class="container py-5">
      <div class="card main-auth-card shadow-sm border-0">
        <div class="card-body p-4 p-lg-5">
          <div class="text-center mb-4">
            <h1 class="app-title">
              Trekking Management Application
            </h1>

            <p class="text-muted mb-0">
              Manage treks, staff, bookings and trekking history.
            </p>
          </div>

          <div class="row g-4">
            <div class="col-lg-5">
              <h4 class="mb-3">System Roles</h4>

              <div class="role-box mb-3">
                <h5>Admin</h5>
                <p class="mb-0 text-muted">
                  Manages treks, staff, trekkers and bookings.
                </p>
              </div>

              <div class="role-box mb-3">
                <h5>Trekking Staff</h5>
                <p class="mb-0 text-muted">
                  Manages assigned treks and participants.
                </p>
              </div>

              <div class="role-box">
                <h5>User (Trekker)</h5>
                <p class="mb-0 text-muted">
                  Browses and books available treks.
                </p>
              </div>
            </div>

            <div class="col-lg-7">
              <div class="card border">
                <div class="card-body p-4">
                  <h3 class="mb-1">Welcome Back</h3>

                  <p class="text-muted">
                    Login to your account.
                  </p>

                  <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                  >
                    {{ errorMessage }}
                  </div>

                  <form @submit.prevent="login">
                    <div class="mb-3">
                      <label
                        for="email"
                        class="form-label"
                      >
                        Email Address
                      </label>

                      <input
                        id="email"
                        v-model.trim="email"
                        type="email"
                        class="form-control"
                        required
                      />
                    </div>

                    <div class="mb-3">
                      <label
                        for="password"
                        class="form-label"
                      >
                        Password
                      </label>

                      <input
                        id="password"
                        v-model="password"
                        type="password"
                        class="form-control"
                        required
                      />
                    </div>

                    <button
                      type="submit"
                      class="btn btn-success w-100"
                      :disabled="loading"
                    >
                      {{
                        loading
                          ? "Logging in..."
                          : "Login"
                      }}
                    </button>
                  </form>

                  <div class="text-center mt-3">
                    <span class="text-muted">
                      New Trekker?
                    </span>

                    <router-link
                      to="/register"
                      class="ms-1"
                    >
                      Create an account
                    </router-link>
                  </div>

                  <div class="alert alert-light border mt-4 mb-0">
                    <strong>Note:</strong>
                    Only Trekkers can register themselves.
                    Admin creates Trek Staff accounts.
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>


<script>
import api from "../services/api";


export default {
  name: "LoginView",

  data() {
    return {
      email: "",
      password: "",
      errorMessage: "",
      loading: false,
    };
  },

  methods: {
    async login() {
      this.errorMessage = "";
      this.loading = true;

      try {
        const response = await api.post(
          "/auth/login",
          {
            email: this.email,
            password: this.password,
          }
        );

        localStorage.setItem(
          "access_token",
          response.data.access_token
        );

        localStorage.setItem(
          "current_user",
          JSON.stringify(response.data.user)
        );

        const role = response.data.user.role;

        if (role === "admin") {
        this.$router.push("/admin/dashboard");
        } else if (role === "staff") {
        this.$router.push("/staff/dashboard");
        } else {
        this.$router.push("/trekker/dashboard");
        }
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to login.";
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>