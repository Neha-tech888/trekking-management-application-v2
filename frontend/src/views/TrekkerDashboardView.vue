<template>
  <div>
    <nav class="navbar bg-white border-bottom">
      <div class="container">
        <span class="navbar-brand fw-bold text-success">
          TMA Trekker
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
          Trekker Dashboard
        </h2>

        <p class="text-muted">
          Welcome, {{ user.name }}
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
        <div class="col-md-4">
          <div class="card shadow-sm text-center h-100">
            <div class="card-body">
              <h6>Available Treks</h6>
              <h2>
                {{ statistics.available_treks }}
              </h2>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card shadow-sm text-center h-100">
            <div class="card-body">
              <h6>Booked Treks</h6>
              <h2>
                {{ statistics.booked_treks }}
              </h2>
            </div>
          </div>
        </div>

        <div class="col-md-4">
          <div class="card shadow-sm text-center h-100">
            <div class="card-body">
              <h6>Completed Treks</h6>
              <h2>
                {{ statistics.completed_treks }}
              </h2>
            </div>
          </div>
        </div>
      </div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <div
            class="d-flex justify-content-between align-items-center"
          >
            <div>
              <h4>My Profile</h4>

              <p class="mb-1">
                <strong>Email:</strong>
                {{ user.email }}
              </p>

              <p class="mb-0">
                <strong>Contact:</strong>
                {{ user.contact }}
              </p>
            </div>

            <button
              class="btn btn-outline-success"
              @click="startProfileEdit"
            >
              Edit Profile
            </button>
          </div>

          <form
            v-if="editingProfile"
            class="mt-3"
            @submit.prevent="updateProfile"
          >
            <div class="row g-3">
              <div class="col-md-6">
                <label class="form-label">
                  Full Name
                </label>

                <input
                  v-model.trim="profileForm.name"
                  type="text"
                  class="form-control"
                  required
                />
              </div>

              <div class="col-md-6">
                <label class="form-label">
                  Contact
                </label>

                <input
                  v-model.trim="profileForm.contact"
                  type="text"
                  class="form-control"
                  required
                />
              </div>
            </div>

            <div class="mt-3 d-flex gap-2">
              <button class="btn btn-success">
                Save Profile
              </button>

              <button
                type="button"
                class="btn btn-secondary"
                @click="editingProfile = false"
              >
                Cancel
              </button>
            </div>
          </form>
        </div>
      </div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h4 class="mb-3">
            Search Available Treks
          </h4>

          <form @submit.prevent="loadTreks">
            <div class="row g-3">
              <div class="col-md-4">
                <label class="form-label">
                  Location
                </label>

                <input
                  v-model.trim="filters.location"
                  type="text"
                  class="form-control"
                  placeholder="Example: Nepal"
                />
              </div>

              <div class="col-md-4">
                <label class="form-label">
                  Difficulty
                </label>

                <select
                  v-model="filters.difficulty"
                  class="form-select"
                >
                  <option value="">
                    All Difficulties
                  </option>
                  <option>Easy</option>
                  <option>Moderate</option>
                  <option>Hard</option>
                </select>
              </div>

              <div class="col-md-4">
                <label class="form-label">
                  Maximum Duration
                </label>

                <input
                  v-model="filters.max_duration"
                  type="number"
                  min="1"
                  class="form-control"
                  placeholder="Days"
                />
              </div>
            </div>

            <div class="mt-3 d-flex gap-2">
              <button class="btn btn-success">
                Search
              </button>

              <button
                type="button"
                class="btn btn-secondary"
                @click="clearFilters"
              >
                Clear
              </button>
            </div>
          </form>
        </div>
      </div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h4 class="mb-3">
            Available Open Treks
          </h4>

          <div
            v-if="treks.length === 0"
            class="alert alert-light border mb-0"
          >
            No open trek matches the selected filters.
          </div>

          <div
            v-else
            class="row g-3"
          >
            <div
              v-for="trek in treks"
              :key="trek.id"
              class="col-md-6"
            >
              <div class="card h-100 border">
                <div class="card-body">
                  <h5 class="text-success">
                    {{ trek.name }}
                  </h5>

                  <p class="mb-1">
                    <strong>Location:</strong>
                    {{ trek.location }}
                  </p>

                  <p class="mb-1">
                    <strong>Difficulty:</strong>
                    {{ trek.difficulty }}
                  </p>

                  <p class="mb-1">
                    <strong>Duration:</strong>
                    {{ trek.duration_days }} days
                  </p>

                  <p class="mb-1">
                    <strong>Dates:</strong>
                    {{ formatDate(trek.start_date) }}
                    to
                    {{ formatDate(trek.end_date) }}
                  </p>

                  <p class="mb-1">
                    <strong>Available Slots:</strong>
                    {{ trek.available_slots }}
                  </p>

                  <p class="mb-3">
                    <strong>Staff:</strong>
                    {{ trek.assigned_staff_name }}
                  </p>

                  <p class="text-muted">
                    {{ trek.description }}
                  </p>

                  <button
                    v-if="!hasActiveBooking(trek.id)"
                    class="btn btn-success w-100"
                    :disabled="trek.available_slots <= 0"
                    @click="bookTrek(trek)"
                  >
                    Book Trek
                  </button>

                  <button
                    v-else
                    class="btn btn-secondary w-100"
                    disabled
                  >
                    Already Booked
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h4 class="mb-3">
            My Trekking History
          </h4>

          <div
            v-if="bookings.length === 0"
            class="alert alert-light border mb-0"
          >
            You have not booked any trek yet.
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
                  <th>Trek Status</th>
                  <th>Booking Status</th>
                  <th>Action</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="booking in bookings"
                  :key="booking.id"
                >
                  <td>
                    <strong>
                      {{ booking.trek_name }}
                    </strong>

                    <br />

                    <small class="text-muted">
                      {{ booking.location }}
                    </small>
                  </td>

                  <td>
                    {{ formatDate(booking.start_date) }}
                    <br />
                    to
                    {{ formatDate(booking.end_date) }}
                  </td>

                  <td>
                    {{ booking.trek_status }}
                  </td>

                  <td>
                    <span
                      class="badge"
                      :class="bookingBadge(booking)"
                    >
                      {{ booking.booking_status }}
                    </span>
                  </td>

                  <td>
                    <button
                      v-if="booking.booking_status === 'Booked'"
                      class="btn btn-danger btn-sm"
                      @click="cancelBooking(booking)"
                    >
                      Cancel
                    </button>

                    <span v-else>
                      No action
                    </span>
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
  name: "TrekkerDashboardView",

  data() {
    return {
      user: {
        name: "",
        email: "",
        contact: "",
      },

      statistics: {
        available_treks: 0,
        booked_treks: 0,
        completed_treks: 0,
      },

      filters: {
        location: "",
        difficulty: "",
        max_duration: "",
      },

      profileForm: {
        name: "",
        contact: "",
      },

      editingProfile: false,
      treks: [],
      bookings: [],
      errorMessage: "",
      successMessage: "",
    };
  },

  created() {
    this.loadAll();
  },

  methods: {
    async loadAll() {
      await Promise.all([
        this.loadDashboard(),
        this.loadTreks(),
        this.loadBookings(),
      ]);
    },

    async loadDashboard() {
      try {
        const response = await api.get(
          "/trekker/dashboard"
        );

        this.user = response.data.user;
        this.statistics = response.data.statistics;

        localStorage.setItem(
          "current_user",
          JSON.stringify(this.user)
        );
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load Trekker dashboard.";
      }
    },

    async loadTreks() {
      this.errorMessage = "";

      const params = {};

      if (this.filters.location) {
        params.location = this.filters.location;
      }

      if (this.filters.difficulty) {
        params.difficulty = this.filters.difficulty;
      }

      if (this.filters.max_duration) {
        params.max_duration =
          this.filters.max_duration;
      }

      try {
        const response = await api.get(
          "/trekker/treks",
          {
            params,
          }
        );

        this.treks = response.data.treks;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load treks.";
      }
    },

    async loadBookings() {
      try {
        const response = await api.get(
          "/trekker/bookings"
        );

        this.bookings = response.data.bookings;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load booking history.";
      }
    },

    async bookTrek(trek) {
      const confirmed = window.confirm(
        `Book ${trek.name}?`
      );

      if (!confirmed) {
        return;
      }

      this.errorMessage = "";
      this.successMessage = "";

      try {
        const response = await api.post(
          `/trekker/bookings/${trek.id}`
        );

        this.successMessage =
          response.data.message;

        await this.loadAll();
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to book the trek.";
      }
    },

    async cancelBooking(booking) {
      const confirmed = window.confirm(
        `Cancel booking for ${booking.trek_name}?`
      );

      if (!confirmed) {
        return;
      }

      this.errorMessage = "";
      this.successMessage = "";

      try {
        const response = await api.put(
          `/trekker/bookings/${booking.id}/cancel`
        );

        this.successMessage =
          response.data.message;

        await this.loadAll();
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to cancel the booking.";
      }
    },

    startProfileEdit() {
      this.profileForm = {
        name: this.user.name,
        contact: this.user.contact,
      };

      this.editingProfile = true;
    },

    async updateProfile() {
      this.errorMessage = "";
      this.successMessage = "";

      try {
        const response = await api.put(
          "/trekker/profile",
          this.profileForm
        );

        this.user = response.data.user;

        localStorage.setItem(
          "current_user",
          JSON.stringify(this.user)
        );

        this.successMessage =
          response.data.message;

        this.editingProfile = false;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to update profile.";
      }
    },

    hasActiveBooking(trekId) {
      return this.bookings.some(
        (booking) => {
          return (
            booking.trek_id === trekId &&
            booking.booking_status === "Booked"
          );
        }
      );
    },

    clearFilters() {
      this.filters = {
        location: "",
        difficulty: "",
        max_duration: "",
      };

      this.loadTreks();
    },

    bookingBadge(booking) {
      if (booking.booking_status === "Completed") {
        return "text-bg-success";
      }

      if (booking.booking_status === "Cancelled") {
        return "text-bg-danger";
      }

      return "text-bg-primary";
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