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
            to="/admin/staff"
            class="btn btn-outline-success btn-sm"
          >
            Trek Staff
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
        Manage Treks
      </h2>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h4>
            {{ form.id ? "Update Trek" : "Create New Trek" }}
          </h4>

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

          <form @submit.prevent="saveTrek">
            <div class="row g-3">
              <div class="col-md-6">
                <label class="form-label">Trek Name</label>
                <input
                  v-model.trim="form.name"
                  type="text"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Location</label>
                <input
                  v-model.trim="form.location"
                  type="text"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-4">
                <label class="form-label">Difficulty</label>
                <select
                  v-model="form.difficulty"
                  class="form-select"
                  required
                >
                  <option>Easy</option>
                  <option>Moderate</option>
                  <option>Hard</option>
                </select>
              </div>

              <div class="col-md-4">
                <label class="form-label">Duration in Days</label>
                <input
                  v-model.number="form.duration_days"
                  type="number"
                  min="1"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-4">
                <label class="form-label">Total Slots</label>
                <input
                  v-model.number="form.total_slots"
                  type="number"
                  min="1"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Start Date</label>
                <input
                  v-model="form.start_date"
                  type="date"
                  class="form-control"
                  :min="today"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">End Date</label>
                <input
                  v-model="form.end_date"
                  type="date"
                  class="form-control"
                  :min="form.start_date || today"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">Status</label>
                <select
                  v-model="form.status"
                  class="form-select"
                >
                  <option>Pending</option>
                  <option>Approved</option>
                  <option>Open</option>
                  <option>Closed</option>
                  <option>Ongoing</option>
                  <option>Completed</option>
                </select>
              </div>

              <div class="col-md-6">
                <label class="form-label">Assigned Trek Staff</label>
                <select
                  v-model="form.assigned_staff_id"
                  class="form-select"
                >
                  <option value="">Not Assigned</option>
                  <option
                    v-for="staff in staffMembers"
                    :key="staff.id"
                    :value="staff.id"
                  >
                    {{ staff.name }}
                  </option>
                </select>
              </div>

              <div class="col-12">
                <label class="form-label">Description</label>
                <textarea
                  v-model.trim="form.description"
                  class="form-control"
                  rows="3"
                ></textarea>
              </div>
            </div>

            <div class="mt-3 d-flex gap-2">
              <button
                type="submit"
                class="btn btn-success"
                :disabled="loading"
              >
                {{ form.id ? "Update Trek" : "Create Trek" }}
              </button>

              <button
                v-if="form.id"
                type="button"
                class="btn btn-secondary"
                @click="resetForm"
              >
                Cancel Update
              </button>
            </div>
          </form>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h4>All Treks</h4>

          <form class="row g-2 mb-3" @submit.prevent="loadTreks">
            <div class="col-md-8">
              <input
                v-model.trim="searchQuery"
                class="form-control"
                placeholder="Search by trek ID, name or location"
              />
            </div>
            <div class="col-md-4 d-flex gap-2">
              <button class="btn btn-success btn-sm" type="submit">Search</button>
              <button class="btn btn-secondary btn-sm" type="button" @click="clearSearch">Clear</button>
            </div>
          </form>

          <div
            v-if="treks.length === 0"
            class="alert alert-light border"
          >
            No treks have been created yet.
          </div>

          <div v-else class="table-responsive">
            <table class="table table-bordered align-middle">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Trek</th>
                  <th>Difficulty</th>
                  <th>Dates</th>
                  <th>Slots</th>
                  <th>Staff</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="trek in treks"
                  :key="trek.id"
                >
                  <td>{{ trek.id }}</td>
                  <td>
                    <strong>{{ trek.name }}</strong>
                    <br />
                    <small class="text-muted">
                      {{ trek.location }}
                    </small>
                  </td>
                  <td>{{ trek.difficulty }}</td>
                  <td>
                    {{ formatDate(trek.start_date) }}
                    <br />
                    to {{ formatDate(trek.end_date) }}
                  </td>
                  <td>
                    {{ trek.available_slots }} / {{ trek.total_slots }}
                  </td>
                  <td>
                    {{ trek.assigned_staff_name || "Not Assigned" }}
                  </td>
                  <td>{{ trek.status }}</td>
                  <td>
                    <div class="d-flex gap-2">
                      <button
                        class="btn btn-warning btn-sm"
                        @click="editTrek(trek)"
                      >
                        Edit
                      </button>

                      <button
                        class="btn btn-danger btn-sm"
                        @click="deleteTrek(trek)"
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import api from "../services/api";

function getTodayString() {
  const now = new Date();
  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

export default {
  name: "AdminTreksView",

  data() {
    return {
      today: getTodayString(),
      form: {
        id: null,
        name: "",
        location: "",
        difficulty: "Easy",
        description: "",
        duration_days: 1,
        total_slots: 1,
        start_date: "",
        end_date: "",
        status: "Pending",
        assigned_staff_id: "",
      },
      treks: [],
      searchQuery: "",
      staffMembers: [],
      errorMessage: "",
      successMessage: "",
      loading: false,
    };
  },

  created() {
    this.loadTreks();
    this.loadStaff();
  },

  methods: {
    async loadTreks() {
      try {
        const response = await api.get("/admin/treks", {
          params: this.searchQuery ? { q: this.searchQuery } : {},
        });
        this.treks = response.data.treks;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load treks.";
      }
    },

    clearSearch() {
      this.searchQuery = "";
      this.loadTreks();
    },

    async loadStaff() {
      try {
        const response = await api.get("/admin/staff");
        this.staffMembers = response.data.staff;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load Trek Staff.";
      }
    },

    async saveTrek() {
      this.errorMessage = "";
      this.successMessage = "";

      if (!this.form.start_date || !this.form.end_date) {
        this.errorMessage = "Start date and end date are required.";
        return;
      }

      if (this.form.start_date < this.today) {
        this.errorMessage = "Start date cannot be in the past.";
        return;
      }

      if (this.form.end_date < this.form.start_date) {
        this.errorMessage = "End date cannot be before start date.";
        return;
      }

      this.loading = true;

      const payload = {
        ...this.form,
        assigned_staff_id:
          this.form.assigned_staff_id || null,
      };

      try {
        let response;

        if (this.form.id) {
          response = await api.put(
            `/admin/treks/${this.form.id}`,
            payload
          );
        } else {
          response = await api.post(
            "/admin/treks",
            payload
          );
        }

        this.successMessage = response.data.message;
        this.resetForm();
        await this.loadTreks();
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to save trek.";
      } finally {
        this.loading = false;
      }
    },

    editTrek(trek) {
      this.form = {
        id: trek.id,
        name: trek.name,
        location: trek.location,
        difficulty: trek.difficulty,
        description: trek.description || "",
        duration_days: trek.duration_days,
        total_slots: trek.total_slots,
        start_date: trek.start_date,
        end_date: trek.end_date,
        status: trek.status,
        assigned_staff_id:
          trek.assigned_staff_id || "",
      };

      window.scrollTo({
        top: 0,
        behavior: "smooth",
      });
    },

    async deleteTrek(trek) {
      const confirmed = window.confirm(
        `Delete ${trek.name}?`
      );

      if (!confirmed) {
        return;
      }

      this.errorMessage = "";
      this.successMessage = "";

      try {
        const response = await api.delete(
          `/admin/treks/${trek.id}`
        );

        this.successMessage = response.data.message;
        await this.loadTreks();
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to delete trek.";
      }
    },

    resetForm() {
      this.form = {
        id: null,
        name: "",
        location: "",
        difficulty: "Easy",
        description: "",
        duration_days: 1,
        total_slots: 1,
        start_date: "",
        end_date: "",
        status: "Pending",
        assigned_staff_id: "",
      };
    },

    formatDate(value) {
      return new Date(`${value}T00:00:00`).toLocaleDateString();
    },

    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");
      this.$router.push("/login");
    },
  },
};
</script>
