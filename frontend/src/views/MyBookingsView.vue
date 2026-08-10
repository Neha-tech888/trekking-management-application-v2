<template>
  <div>
    <nav class="navbar navbar-expand-lg bg-white border-bottom">
      <div class="container">
        <router-link to="/trekker/dashboard" class="navbar-brand fw-bold text-success">
          TMA Trekker
        </router-link>
        <div class="d-flex gap-2 flex-wrap">
          <router-link to="/trekker/dashboard" class="btn btn-outline-success btn-sm">Dashboard</router-link>
          <router-link to="/trekker/profile" class="btn btn-outline-success btn-sm">Profile</router-link>
          <router-link to="/trekker/bookings" class="btn btn-outline-success btn-sm">My Bookings</router-link>
          <router-link to="/trekker/notifications" class="btn btn-outline-success btn-sm">Notifications</router-link>
          <button class="btn btn-outline-danger btn-sm" @click="logout">Logout</button>
        </div>
      </div>
    </nav>

    <main class="container py-4">
      <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
        <div>
          <h2>My Bookings</h2>
          <p class="text-muted mb-0">View trekking history and export it using a Celery background job.</p>
        </div>
        <button class="btn btn-success" :disabled="exporting" @click="requestExport">
          {{ exporting ? "Queuing Export..." : "Export Booking History CSV" }}
        </button>
      </div>

      <div v-if="loading" class="alert alert-info mt-3">Loading bookings...</div>
      <div v-if="errorMessage" class="alert alert-danger mt-3">{{ errorMessage }}</div>
      <div v-if="successMessage" class="alert alert-success mt-3">{{ successMessage }}</div>

      <div v-if="bookings.length === 0 && !loading" class="alert alert-light border mt-4">
        No bookings available.
      </div>

      <div v-if="bookings.length > 0" class="table-responsive">
        <table class="table table-bordered mt-4 align-middle">
          <thead>
            <tr>
              <th>Trek</th>
              <th>Location</th>
              <th>Booking Date</th>
              <th>Trek Dates</th>
              <th>Status</th>
              <th>Payment</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="booking in bookings" :key="booking.id">
              <td>{{ booking.trek_name }}</td>
              <td>{{ booking.location }}</td>
              <td>{{ formatDateTime(booking.booking_date) }}</td>
              <td>{{ formatDate(booking.start_date) }} to {{ formatDate(booking.end_date) }}</td>
              <td>{{ booking.booking_status }}</td>
              <td>{{ booking.payment_status }}</td>
              <td>
                <button
                  v-if="booking.booking_status === 'Booked' && !['Ongoing', 'Completed'].includes(booking.trek_status)"
                  class="btn btn-outline-danger btn-sm"
                  @click="cancelBooking(booking)"
                >
                  Cancel
                </button>
                <span v-else class="text-muted">-</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="card shadow-sm mt-4">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-center flex-wrap gap-2">
            <h4 class="mb-0">Background Export Jobs</h4>
            <button class="btn btn-outline-secondary btn-sm" @click="loadExportJobs">Refresh Status</button>
          </div>
          <p class="text-muted mt-2">
            The export is queued through Celery and Redis. When the worker finishes, the Download button becomes available.
          </p>

          <div v-if="exportJobs.length === 0" class="alert alert-light border mb-0">
            No export job has been requested yet.
          </div>

          <div v-else class="table-responsive">
            <table class="table table-bordered align-middle mt-3 mb-0">
              <thead><tr><th>Job</th><th>Created</th><th>Status</th><th>Action</th></tr></thead>
              <tbody>
                <tr v-for="job in exportJobs" :key="job.id">
                  <td>#{{ job.id }}</td>
                  <td>{{ formatDateTime(job.created_at) }}</td>
                  <td>
                    <span :class="statusClass(job.status)">{{ job.status }}</span>
                    <small v-if="job.error_message" class="d-block text-danger">{{ job.error_message }}</small>
                  </td>
                  <td>
                    <button
                      v-if="job.status === 'Completed'"
                      class="btn btn-primary btn-sm"
                      @click="downloadExport(job)"
                    >
                      Download CSV
                    </button>
                    <span v-else class="text-muted">Wait for worker</span>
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
  name: "MyBookingsView",
  data() {
    return {
      bookings: [],
      exportJobs: [],
      loading: false,
      exporting: false,
      errorMessage: "",
      successMessage: "",
      pollTimer: null,
    };
  },
  created() {
    this.loadBookings();
    this.loadExportJobs();
    this.pollTimer = window.setInterval(() => {
      if (this.exportJobs.some((job) => ["Queued", "Processing"].includes(job.status))) {
        this.loadExportJobs();
      }
    }, 3000);
  },
  beforeUnmount() {
    if (this.pollTimer) window.clearInterval(this.pollTimer);
  },
  methods: {
    async loadBookings() {
      this.errorMessage = "";
      try {
        this.loading = true;
        const response = await api.get("/trekker/bookings");
        this.bookings = response.data.bookings;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load bookings.";
      } finally {
        this.loading = false;
      }
    },
    async cancelBooking(booking) {
      if (!window.confirm(`Cancel your booking for ${booking.trek_name}?`)) return;
      this.errorMessage = "";
      this.successMessage = "";
      try {
        const response = await api.put(`/trekker/bookings/${booking.id}/cancel`);
        this.successMessage = response.data.message;
        await this.loadBookings();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to cancel booking.";
      }
    },
    async requestExport() {
      this.errorMessage = "";
      this.successMessage = "";
      this.exporting = true;
      try {
        const response = await api.post("/trekker/exports/bookings");
        this.successMessage = response.data.message;
        await this.loadExportJobs();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to queue export.";
      } finally {
        this.exporting = false;
      }
    },
    async loadExportJobs() {
      try {
        const response = await api.get("/trekker/exports");
        this.exportJobs = response.data.jobs;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load export jobs.";
      }
    },
    async downloadExport(job) {
      try {
        const response = await api.get(`/trekker/exports/${job.id}/download`, { responseType: "blob" });
        const url = window.URL.createObjectURL(response.data);
        const link = document.createElement("a");
        link.href = url;
        link.download = job.filename || `booking_history_${job.id}.csv`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to download export.";
      }
    },
    statusClass(status) {
      if (status === "Completed") return "badge bg-success";
      if (status === "Failed") return "badge bg-danger";
      if (status === "Processing") return "badge bg-primary";
      return "badge bg-warning text-dark";
    },
    formatDate(value) {
      return new Date(`${value}T00:00:00`).toLocaleDateString();
    },
    formatDateTime(value) {
      return new Date(value).toLocaleString();
    },
    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");
      this.$router.push("/login");
    },
  },
};
</script>
