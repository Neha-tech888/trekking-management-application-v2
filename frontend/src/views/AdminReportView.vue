<template>
  <div>
    <nav class="navbar navbar-expand-lg bg-white border-bottom">
      <div class="container">
        <router-link to="/admin/dashboard" class="navbar-brand fw-bold text-success">
          TMA Admin
        </router-link>
        <div class="d-flex gap-2 flex-wrap">
          <router-link to="/admin/dashboard" class="btn btn-outline-success btn-sm">Dashboard</router-link>
          <router-link to="/admin/staff" class="btn btn-outline-success btn-sm">Trek Staff</router-link>
          <router-link to="/admin/treks" class="btn btn-outline-success btn-sm">Treks</router-link>
          <router-link to="/admin/users" class="btn btn-outline-success btn-sm">Users</router-link>
          <router-link to="/admin/bookings" class="btn btn-outline-success btn-sm">Bookings</router-link>
          <button class="btn btn-outline-danger btn-sm" @click="logout">Logout</button>
        </div>
      </div>
    </nav>

    <main class="container py-4">
      <h2 class="app-title">Reports and Background Jobs</h2>
      <p class="text-muted">
        Monthly analytics, Redis cache status, Celery jobs and generated reports.
      </p>

      <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>
      <div v-if="successMessage" class="alert alert-success">{{ successMessage }}</div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h4>System Status</h4>
          <div class="row g-3 mt-1">
            <div class="col-md-3"><strong>Redis Cache</strong><br />{{ yesNo(status.redis_cache) }}</div>
            <div class="col-md-3"><strong>Redis Broker</strong><br />{{ yesNo(status.redis_broker) }}</div>
            <div class="col-md-3"><strong>Celery</strong><br />{{ yesNo(status.celery_configured) }}</div>
            <div class="col-md-3"><strong>Cache Expiry</strong><br />{{ status.cache_expiry_seconds || 0 }} seconds</div>
          </div>
          <hr />
          <small class="text-muted">
            Daily reminders: {{ status.daily_reminder_schedule || "-" }} | Monthly report:
            {{ status.monthly_report_schedule || "-" }}
          </small>
        </div>
      </div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <div class="row g-3 align-items-end">
            <div class="col-md-3">
              <label class="form-label">Year</label>
              <input v-model.number="year" type="number" class="form-control" min="2000" max="2100" />
            </div>
            <div class="col-md-3">
              <label class="form-label">Month</label>
              <select v-model.number="month" class="form-select">
                <option v-for="item in months" :key="item.value" :value="item.value">
                  {{ item.label }}
                </option>
              </select>
            </div>
            <div class="col-md-6 d-flex gap-2 flex-wrap">
              <button class="btn btn-success" @click="loadReport">Load Report</button>
              <button class="btn btn-primary" @click="generateReport">Generate HTML Report</button>
              <button class="btn btn-warning" @click="runReminders">Run Reminder Job Now</button>
            </div>
          </div>
        </div>
      </div>

      <div class="row g-3 mb-4">
        <div class="col-md-4">
          <div class="card shadow-sm h-100"><div class="card-body text-center">
            <h6>Treks Conducted</h6><h2>{{ report.conducted_treks || 0 }}</h2>
          </div></div>
        </div>
        <div class="col-md-4">
          <div class="card shadow-sm h-100"><div class="card-body text-center">
            <h6>Users Participated</h6><h2>{{ report.participated_users || 0 }}</h2>
          </div></div>
        </div>
        <div class="col-md-4">
          <div class="card shadow-sm h-100"><div class="card-body text-center">
            <h6>Bookings Created</h6><h2>{{ report.total_bookings || 0 }}</h2>
          </div></div>
        </div>
      </div>

      <div class="card shadow-sm mb-4">
        <div class="card-body">
          <h4>Popular Treks</h4>
          <div v-if="!report.popular_treks || report.popular_treks.length === 0" class="alert alert-light border mb-0">
            No booking data for this month.
          </div>
          <table v-else class="table table-bordered mt-3">
            <thead><tr><th>Trek</th><th>Bookings</th></tr></thead>
            <tbody>
              <tr v-for="trek in report.popular_treks" :key="trek.trek_id">
                <td>{{ trek.trek_name }}</td><td>{{ trek.booking_count }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card shadow-sm">
        <div class="card-body">
          <h4>Generated Monthly Report Files</h4>
          <div v-if="files.length === 0" class="alert alert-light border mb-0">No report file generated yet.</div>
          <div v-else class="d-flex flex-column gap-2 mt-3">
            <div v-for="file in files" :key="file.filename" class="border rounded p-2 d-flex justify-content-between align-items-center">
              <span>{{ file.filename }}</span>
              <button class="btn btn-outline-primary btn-sm" @click="downloadReport(file.filename)">Download</button>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import api from "../services/api";

export default {
  name: "AdminReportView",
  data() {
    const now = new Date();
    return {
      year: now.getFullYear(),
      month: now.getMonth() + 1,
      report: {},
      status: {},
      files: [],
      errorMessage: "",
      successMessage: "",
      months: [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December",
      ].map((label, index) => ({ label, value: index + 1 })),
    };
  },
  created() {
    this.loadAll();
  },
  methods: {
    async loadAll() {
      await Promise.all([this.loadReport(), this.loadStatus(), this.loadFiles()]);
    },
    async loadReport() {
      this.errorMessage = "";
      try {
        const response = await api.get("/admin/report", { params: { year: this.year, month: this.month } });
        this.report = response.data.report;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load report.";
      }
    },
    async loadStatus() {
      try {
        const response = await api.get("/admin/system-status");
        this.status = response.data;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load system status.";
      }
    },
    async loadFiles() {
      try {
        const response = await api.get("/admin/report/files");
        this.files = response.data.files;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load report files.";
      }
    },
    async generateReport() {
      this.errorMessage = "";
      this.successMessage = "";
      try {
        const response = await api.post("/admin/report/generate", null, { params: { year: this.year, month: this.month } });
        this.successMessage = response.data.message + " Refresh the file list after the Celery worker completes it.";
        setTimeout(() => this.loadFiles(), 2500);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to queue report.";
      }
    },
    async runReminders() {
      this.errorMessage = "";
      this.successMessage = "";
      try {
        const response = await api.post("/admin/jobs/reminders/run");
        this.successMessage = response.data.message;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to queue reminders.";
      }
    },
    async downloadReport(filename) {
      try {
        const response = await api.get(`/admin/report/files/${encodeURIComponent(filename)}`, { responseType: "blob" });
        const url = window.URL.createObjectURL(response.data);
        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to download report.";
      }
    },
    yesNo(value) {
      return value ? "Connected / Ready" : "Not Connected";
    },
    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");
      this.$router.push("/login");
    },
  },
};
</script>
