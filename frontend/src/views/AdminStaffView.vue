<template>
  <div>
    <nav class="navbar bg-white border-bottom">
      <div class="container">
        <router-link
          to="/admin/dashboard"
          class="navbar-brand fw-bold text-success"
        >
          TMA Admin
        </router-link>

        <div class="d-flex gap-2">
          <router-link
            to="/admin/dashboard"
            class="btn btn-outline-secondary btn-sm"
          >
            Dashboard
          </router-link>

          <router-link
            to="/admin/treks"
            class="btn btn-outline-success btn-sm"
          >
            Treks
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
      <h2 class="app-title mb-4">
        Manage Trek Staff
      </h2>

      <div class="row g-4">
        <div class="col-lg-5">
          <div class="card shadow-sm">
            <div class="card-body">
              <h4>Create Trek Staff</h4>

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

              <form @submit.prevent="createStaff">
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
                  <label class="form-label">Email</label>
                  <input
                    v-model.trim="form.email"
                    type="email"
                    class="form-control"
                    required
                  />
                </div>

                <div class="mb-3">
                  <label class="form-label">Contact</label>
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
                  <label class="form-label">Experience in Years</label>
                  <input
                    v-model.number="form.experience_years"
                    type="number"
                    min="0"
                    class="form-control"
                    required
                  />
                </div>

                <div class="mb-3">
                  <label class="form-label">Specialization</label>
                  <input
                    v-model.trim="form.specialization"
                    type="text"
                    class="form-control"
                    placeholder="First Aid, High Altitude"
                  />
                </div>

                <div class="mb-3">
                  <label class="form-label">Short Bio</label>
                  <textarea
                    v-model.trim="form.bio"
                    class="form-control"
                    rows="3"
                  ></textarea>
                </div>

                <button
                  type="submit"
                  class="btn btn-success w-100"
                  :disabled="loading"
                >
                  {{ loading ? "Creating..." : "Create Staff" }}
                </button>
              </form>
            </div>
          </div>
        </div>

        <div class="col-lg-7">
          <div class="card shadow-sm">
            <div class="card-body">
              <h4>Trek Staff List</h4>

              <form class="row g-2 mb-3" @submit.prevent="loadStaff">
                <div class="col-md-8">
                  <input
                    v-model.trim="searchQuery"
                    class="form-control"
                    placeholder="Search by staff ID, name or email"
                  />
                </div>
                <div class="col-md-4 d-flex gap-2">
                  <button class="btn btn-success btn-sm" type="submit">Search</button>
                  <button class="btn btn-secondary btn-sm" type="button" @click="clearSearch">Clear</button>
                </div>
              </form>

              <div
                v-if="staffMembers.length === 0"
                class="alert alert-light border"
              >
                No Trek Staff has been created yet.
              </div>

              <div v-else class="table-responsive">
                <table class="table table-bordered align-middle">
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Experience</th>
                      <th>Specialization</th>
                      <th>Assigned Treks</th>
                    </tr>
                  </thead>

                  <tbody>
                    <tr
                      v-for="staff in staffMembers"
                      :key="staff.id"
                    >
                      <td>{{ staff.name }}</td>
                      <td>{{ staff.email }}</td>
                      <td>{{ staff.experience_years }} years</td>
                      <td>{{ staff.specialization || "-" }}</td>
                      <td>{{ staff.assigned_trek_count }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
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
  name: "AdminStaffView",

  data() {
    return {
      form: {
        name: "",
        email: "",
        contact: "",
        password: "",
        experience_years: 0,
        specialization: "",
        bio: "",
      },
      staffMembers: [],
      searchQuery: "",
      errorMessage: "",
      successMessage: "",
      loading: false,
    };
  },

  created() {
    this.loadStaff();
  },

  methods: {
    async loadStaff() {
      try {
        const response = await api.get("/admin/staff", {
          params: this.searchQuery ? { q: this.searchQuery } : {},
        });
        this.staffMembers = response.data.staff;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load Trek Staff.";
      }
    },

    clearSearch() {
      this.searchQuery = "";
      this.loadStaff();
    },

    async createStaff() {
      this.errorMessage = "";
      this.successMessage = "";

      if (!hasValidPhoneLength(this.form.contact)) {
        this.errorMessage =
          "Phone number must contain 7 to 15 digits.";
        return;
      }

      this.loading = true;

      try {
        const response = await api.post(
          "/admin/staff",
          this.form
        );

        this.successMessage = response.data.message;

        this.form = {
          name: "",
          email: "",
          contact: "",
          password: "",
          experience_years: 0,
          specialization: "",
          bio: "",
        };

        await this.loadStaff();
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to create Trek Staff.";
      } finally {
        this.loading = false;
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
