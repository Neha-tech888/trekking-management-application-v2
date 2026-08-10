<template>
  <div class="auth-page">
    <div class="container py-5">
      <div class="card form-card shadow-sm">
        <div class="card-body p-4">
          <h2 class="app-title">
            Create Trekker Account
          </h2>

          <p class="text-muted">
            Register as a User (Trekker).
          </p>

          <div
            v-if="errorMessage"
            class="alert alert-danger"
          >
            {{ errorMessage }}
          </div>

          <div
            v-if="successMessage"
            class="alert alert-success"
          >
            {{ successMessage }}
          </div>

          <form @submit.prevent="register">
            <div class="mb-3">
              <label class="form-label">Full Name</label>
              <input
                v-model.trim="form.name"
                type="text"
                class="form-control"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Email Address</label>
              <input
                v-model.trim="form.email"
                type="email"
                class="form-control"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Contact Number</label>
              <input
                v-model.trim="form.contact"
                type="tel"
                class="form-control"
                placeholder="Example: +8801712345678"
                required
              />
              <div class="form-text">
                Use a valid phone number with 7 to 15 digits.
              </div>
            </div>

            <div class="mb-3">
              <label class="form-label">Password</label>
              <input
                v-model="form.password"
                type="password"
                class="form-control"
                minlength="4"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Confirm Password</label>
              <input
                v-model="confirmPassword"
                type="password"
                class="form-control"
                minlength="4"
                required
              />
            </div>

            <button
              type="submit"
              class="btn btn-success w-100"
              :disabled="loading"
            >
              {{ loading ? "Registering..." : "Register" }}
            </button>
          </form>

          <div class="text-center mt-3">
            <span class="text-muted">Already registered?</span>
            <router-link to="/login" class="ms-1">
              Login here
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import api from "../services/api";

function hasValidPhoneLength(value) {
  const digits = String(value || "").replace(/\D/g, "");
  return digits.length >= 7 && digits.length <= 15;
}

export default {
  name: "RegisterView",

  data() {
    return {
      form: {
        name: "",
        email: "",
        contact: "",
        password: "",
      },
      confirmPassword: "",
      errorMessage: "",
      successMessage: "",
      loading: false,
    };
  },

  methods: {
    async register() {
      this.errorMessage = "";
      this.successMessage = "";

      if (!hasValidPhoneLength(this.form.contact)) {
        this.errorMessage =
          "Phone number must contain 7 to 15 digits.";
        return;
      }

      if (this.form.password !== this.confirmPassword) {
        this.errorMessage =
          "The two passwords do not match.";
        return;
      }

      this.loading = true;

      try {
        const response = await api.post(
          "/auth/register",
          this.form
        );

        this.successMessage = response.data.message;

        this.form = {
          name: "",
          email: "",
          contact: "",
          password: "",
        };

        this.confirmPassword = "";

        setTimeout(() => {
          this.$router.push("/login");
        }, 1000);
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Registration failed.";
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>
