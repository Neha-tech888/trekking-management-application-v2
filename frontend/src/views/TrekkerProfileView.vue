<template>
  <div>
    <nav class="navbar navbar-expand-lg bg-white border-bottom">
      <div class="container">
        <router-link
          to="/trekker/dashboard"
          class="navbar-brand fw-bold text-success"
        >
          TMA Trekker
        </router-link>

        <div class="d-flex gap-2">
          <router-link
            to="/trekker/dashboard"
            class="btn btn-outline-success btn-sm"
          >
            Dashboard
          </router-link>

          <router-link
            to="/trekker/profile"
            class="btn btn-outline-success btn-sm"
          >
            Profile
          </router-link>

          <router-link
            to="/trekker/bookings"
            class="btn btn-outline-success btn-sm"
          >
            My Bookings
          </router-link>

          <router-link
            to="/trekker/notifications"
            class="btn btn-outline-success btn-sm"
          >
            Notifications
          </router-link>

          <button
            class="btn btn-outline-danger btn-sm"
            @click="logout"
          >
            Logout
          </button>
        </div>
      </div>
    </nav>

    <main class="container py-4">
      <h2 class="app-title mb-4">My Profile</h2>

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

      <div class="card shadow-sm">
        <div class="card-body">
          <h5>{{ user.name }}</h5>

          <p><strong>Email:</strong> {{ user.email }}</p>
          <p><strong>Contact:</strong> {{ user.contact }}</p>
          <p><strong>Role:</strong> {{ user.role }}</p>

          <button
            v-if="!editMode"
            class="btn btn-success"
            @click="startEditing"
          >
            Edit Profile
          </button>

          <div v-if="editMode" class="mt-4">
            <hr />

            <div class="mb-3">
              <label class="form-label">Full Name</label>
              <input
                v-model.trim="editForm.name"
                class="form-control"
                type="text"
                required
              />
            </div>

            <div class="mb-3">
              <label class="form-label">Contact</label>
              <input
                v-model.trim="editForm.contact"
                class="form-control"
                type="tel"
                placeholder="Example: +8801712345678"
                required
              />
              <div class="form-text">
                Use a valid phone number with 7 to 15 digits.
              </div>
            </div>

            <div class="d-flex gap-2">
              <button
                class="btn btn-primary"
                @click="updateProfile"
              >
                Save
              </button>

              <button
                class="btn btn-secondary"
                @click="cancelEditing"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import api from "../services/api";

function hasValidPhoneLength(value) {
  const digits = String(value || "").replace(/\D/g, "");
  return digits.length >= 7 && digits.length <= 15;
}

export default {
  name: "TrekkerProfileView",

  data() {
    return {
      user: {
        name: "",
        email: "",
        contact: "",
        role: "trekker",
      },
      editForm: {
        name: "",
        contact: "",
      },
      editMode: false,
      errorMessage: "",
      successMessage: "",
    };
  },

  created() {
    this.loadProfile();
  },

  methods: {
    async loadProfile() {
      try {
        const response = await api.get("/auth/me");
        this.user = response.data.user;

        localStorage.setItem(
          "current_user",
          JSON.stringify(this.user)
        );
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load your profile.";
      }
    },

    startEditing() {
      this.errorMessage = "";
      this.successMessage = "";
      this.editForm = {
        name: this.user.name,
        contact: this.user.contact,
      };
      this.editMode = true;
    },

    cancelEditing() {
      this.editMode = false;
      this.errorMessage = "";
    },

    async updateProfile() {
      this.errorMessage = "";
      this.successMessage = "";

      if (!this.editForm.name) {
        this.errorMessage = "Name is required.";
        return;
      }

      if (!hasValidPhoneLength(this.editForm.contact)) {
        this.errorMessage =
          "Phone number must contain 7 to 15 digits.";
        return;
      }

      try {
        const response = await api.put(
          "/trekker/profile",
          this.editForm
        );

        this.user = response.data.user;
        this.successMessage = response.data.message;
        this.editMode = false;

        localStorage.setItem(
          "current_user",
          JSON.stringify(this.user)
        );
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to update profile.";
      }
    },

    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");
      this.$router.push("/login");
    },
  },
};
</script>
