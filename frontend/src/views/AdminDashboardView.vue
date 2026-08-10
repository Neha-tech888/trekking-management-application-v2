<template>
  <div>
    <nav class="navbar navbar-expand-lg bg-white border-bottom">
    <div class="container">

      <router-link
        to="/admin/dashboard"
        class="navbar-brand fw-bold text-success"
      >
        TMA Admin
      </router-link>


      <div class="d-flex gap-2">

      <router-link
      to="/admin/staff"
      class="btn btn-outline-success btn-sm"
      >
      Trek Staff
      </router-link>


      <router-link
      to="/admin/treks"
      class="btn btn-outline-success btn-sm"
      >
      Treks
      </router-link>


        <router-link
          to="/admin/users"
          class="btn btn-outline-success btn-sm"
        >
          Users
        </router-link>


        <router-link
          to="/admin/bookings"
          class="btn btn-outline-success btn-sm"
        >
          Bookings
        </router-link>


        <router-link
          to="/admin/reports"
          class="btn btn-outline-success btn-sm"
        >
          Reports & Jobs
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
      <div class="mb-4">
        <h2 class="app-title">
          Admin Dashboard
        </h2>

        <p class="text-muted">
          Welcome, {{ currentUser.name }}
        </p>
      </div>

      <div
        v-if="errorMessage"
        class="alert alert-danger"
      >
        {{ errorMessage }}
      </div>

      <div class="row g-3 mb-4">
        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Total Treks</h6>
              <h2>{{ statistics.total_treks }}</h2>
            </div>
          </div>
        </div>

        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Total Trekkers</h6>
              <h2>{{ statistics.total_trekkers }}</h2>
            </div>
          </div>
        </div>

        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Total Staff</h6>
              <h2>{{ statistics.total_staff }}</h2>
            </div>
          </div>
        </div>

        <div class="col-md-6 col-xl-3">
          <div class="card shadow-sm h-100">
            <div class="card-body text-center">
              <h6>Total Bookings</h6>
              <h2>{{ statistics.total_bookings }}</h2>
            </div>
          </div>
        </div>
      </div>
      <div class="card shadow-sm mb-4">

        <div class="card-body">

        <h4 class="mb-3">
        Export Data
        </h4>


        <div class="d-flex gap-3">


        <button
        class="btn btn-success"
        @click="exportCSV('users')"
        >
        Export Users CSV
        </button>


        <button
        class="btn btn-primary"
        @click="exportCSV('bookings')"
        >
        Export Bookings CSV
        </button>


        <button
        class="btn btn-warning"
        @click="exportCSV('treks')"
        >
        Export Treks CSV
        </button>


        </div>


        </div>

        </div>

        <AdminChart
          :statistics="statistics"
        />

        <div class="card shadow-sm">
        <div class="card-body">
          <h4 class="mb-3">
            
            Recent Bookings
          </h4>
          
          <div
            v-if="recentBookings.length === 0"
            class="alert alert-light border mb-0"
          >
            No bookings have been created yet.
          </div>

          <div
            v-else
            class="table-responsive"
          >
            <table class="table table-bordered align-middle">
              <thead>
                <tr>
                  <th>Booking ID</th>
                  <th>Trekker</th>
                  <th>Trek</th>
                  <th>Date</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="booking in recentBookings"
                  :key="booking.id"
                >
                  <td>{{ booking.id }}</td>
                  <td>{{ booking.trekker_name }}</td>
                  <td>{{ booking.trek_name }}</td>
                  <td>
                    {{ formatDate(booking.booking_date) }}
                  </td>
                  <td>{{ booking.status }}</td>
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
import AdminChart from "../components/AdminCharts.vue";

export default {

  name: "AdminDashboardView",

  components: {
    AdminChart,
  },

  data() {

    return {
      currentUser: {
        name: "",
      },

      statistics: {
        total_treks: 0,
        total_trekkers: 0,
        total_staff: 0,
        total_bookings: 0,
      },

      recentBookings: [],
      errorMessage: "",
    };
  },

  created() {
    const savedUser =
      localStorage.getItem("current_user");

    if (savedUser) {
      this.currentUser = JSON.parse(savedUser);
    }

    this.loadDashboard();
  },

  methods: {
    async loadDashboard() {
      try {
        const response = await api.get(
          "/admin/dashboard"
        );

        this.statistics =
          response.data.statistics;

        this.recentBookings =
          response.data.recent_bookings;
      } catch (error) {
        this.errorMessage =
          error.response?.data?.message ||
          "Unable to load Admin dashboard.";
      }
    },


    async exportCSV(type){

    try{

    const response = await api.get(
    `/admin/export/${type}`,
    {
    responseType:"blob"
    }
    );


    const url = window.URL.createObjectURL(
    response.data
    );


    const link=document.createElement("a");

    link.href=url;

    link.download=`${type}.csv`;

    document.body.appendChild(link);

    link.click();

    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);


    }

    catch(error){

    console.log(error);

    this.errorMessage="Unable to export CSV.";

    }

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