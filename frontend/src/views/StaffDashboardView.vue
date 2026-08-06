<template>
  <div>
    <nav class="navbar bg-white border-bottom">
      <div class="container">
        <span class="navbar-brand fw-bold text-success">
          TMA Trek Staff
        </span>

        <button
          class="btn btn-outline-danger btn-sm"
          @click="logout"
        >
          Logout
        </button>
      </div>
    </nav>

    <main class="container py-4">
      <div class="mb-4">
        <h2 class="app-title">
          Trek Staff Dashboard
        </h2>

        <p class="text-muted mb-0">
          Welcome, {{ staff.name }}
        </p>
      </div>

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

      <div class="row g-3 mb-4">
        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Assigned Treks</h6>
              <h2>
                {{ statistics.assigned_treks }}
              </h2>
            </div>
          </div>
        </div>

        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Open Treks</h6>
              <h2>
                {{ statistics.open_treks }}
              </h2>
            </div>
          </div>
        </div>

        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Completed Treks</h6>
              <h2>
                {{ statistics.completed_treks }}
              </h2>
            </div>
          </div>
        </div>

        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Registered Trekkers</h6>
              <h2>
                {{ statistics.registered_trekkers }}
              </h2>
            </div>
          </div>
        </div>
      </div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h4 class="mb-3">
            Assigned Treks
          </h4>

          <div
            v-if="treks.length === 0"
            class="alert alert-light border mb-0"
          >
            No trek has been assigned to you.
          </div>

          <div
            v-else
            class="table-responsive"
          >
            <table class="table table-bordered align-middle">
              <thead>
                <tr>
                  <th>Trek</th>
                  <th>Dates</th>
                  <th>Slots</th>
                  <th>Participants</th>
                  <th>Status</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="trek in treks"
                  :key="trek.id"
                >
                  <td>
                    <strong>
                      {{ trek.name }}
                    </strong>

                    <br />

                    <small class="text-muted">
                      {{ trek.location }}
                    </small>
                  </td>

                  <td>
                    {{ formatDate(trek.start_date) }}
                    <br />
                    to
                    {{ formatDate(trek.end_date) }}
                  </td>

                  <td>
                    {{ trek.available_slots }}
                    /
                    {{ trek.total_slots }}
                  </td>

                  <td>
                    {{ trek.registered_count }}
                  </td>

                  <td>
                    <span class="badge text-bg-success">
                      {{ trek.status }}
                    </span>
                  </td>

                  <td>
                    <div class="d-flex gap-2 flex-wrap">
                      <button
                        class="btn btn-warning btn-sm"
                        @click="selectTrek(trek)"
                      >
                        Manage
                      </button>

                      <button
                        class="btn btn-info btn-sm"
                        @click="loadParticipants(trek)"
                      >
                        Participants
                      </button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div
        v-if="selectedTrek"
        class="card shadow-sm mb-4"
      >
        <div class="card-body">
          <h4>
            Manage {{ selectedTrek.name }}
          </h4>

          <p class="text-muted">
            You can update only available slots and status.
          </p>

          <form @submit.prevent="updateTrek">
            <div class="row g-3">
              <div class="col-md-6">
                <label class="form-label">
                  Available Slots
                </label>

                <input
                  v-model.number="editForm.available_slots"
                  type="number"
                  min="0"
                  :max="selectedTrek.total_slots"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">
                  Trek Status
                </label>

                <select
                  v-model="editForm.status"
                  class="form-select"
                  required
                >
                  <option>Open</option>
                  <option>Closed</option>
                  <option>Ongoing</option>
                  <option>Completed</option>
                </select>
              </div>
            </div>

            <div class="mt-3 d-flex gap-2">
              <button
                type="submit"
                class="btn btn-success"
                :disabled="loading"
              >
                Save Changes
              </button>

              <button
                type="button"
                class="btn btn-secondary"
                @click="selectedTrek = null"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>

      <div
        v-if="participantTrek"
        class="card shadow-sm"
      >
        <div class="card-body">
          <div
            class="d-flex justify-content-between align-items-center"
          >
            <h4>
              Participants: {{ participantTrek.name }}
            </h4>

            <button
              class="btn btn-secondary btn-sm"
              @click="closeParticipants"
            >
              Close
            </button>
          </div>

          <div
            v-if="participants.length === 0"
            class="alert alert-light border mt-3 mb-0"
          >
            No participant has booked this trek.
          </div>

          <div
            v-else
            class="table-responsive mt-3"
          >
            <table class="table table-bordered">
              <thead>
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Contact</th>
                  <th>Booking Date</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="participant in participants"
                  :key="participant.booking_id"
                >
                  <td>{{ participant.name }}</td>
                  <td>{{ participant.email }}</td>
                  <td>{{ participant.contact }}</td>
                  <td>
                    {{
                      formatDate(
                        participant.booking_date
                      )
                    }}
                  </td>
                  <td>
                    {{ participant.booking_status }}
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


export default {
  name: "StaffDashboardView",

  data() {
    return {
      staff: {
        name: "",
      },

      statistics: {
        assigned_treks: 0,
        open_treks: 0,
        completed_treks: 0,
        registered_trekkers: 0,
      },

      treks: [],
      selectedTrek: null,

      editForm: {
        available_slots: 0,
        status: "Open",
      },

      participantTrek: null,
      participants: [],

      errorMessage: "",
      successMessage: "",
      loading: false,
    };
  },

  created() {
    this.loadDashboard();
  },

  methods: {
    async loadDashboard() {
      this.errorMessage = "";

      try {
        const response = await api.get(
          "/staff/dashboard"
        );

        this.staff = response.data.staff;
        this.statistics = response.data.statistics;
        this.treks = response.data.treks;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load Staff dashboard.";
      }
    },

    selectTrek(trek) {
      this.selectedTrek = trek;

      this.editForm = {
        available_slots: trek.available_slots,
        status: trek.status,
      };

      window.scrollTo({
        top: document.body.scrollHeight,
        behavior: "smooth",
      });
    },

    async updateTrek() {
      this.errorMessage = "";
      this.successMessage = "";
      this.loading = true;

      try {
        const response = await api.put(
          `/staff/treks/${this.selectedTrek.id}`,
          this.editForm
        );

        this.successMessage =
          response.data.message;

        this.selectedTrek = null;

        await this.loadDashboard();
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to update the trek.";
      } finally {
        this.loading = false;
      }
    },

    async loadParticipants(trek) {
      this.errorMessage = "";

      try {
        const response = await api.get(
          `/staff/treks/${trek.id}/participants`
        );

        this.participantTrek = response.data.trek;
        this.participants =
          response.data.participants;

        window.scrollTo({
          top: document.body.scrollHeight,
          behavior: "smooth",
        });
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load participants.";
      }
    },

    closeParticipants() {
      this.participantTrek = null;
      this.participants = [];
    },

    formatDate(dateValue) {
      return new Date(dateValue).toLocaleDateString();
    },

    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");

      this.$router.push("/login");
    },
  },
};
</script>