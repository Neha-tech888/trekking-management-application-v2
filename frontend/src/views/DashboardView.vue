<template>
  <div class="container">
    <div class="card dashboard-card shadow-sm">
      <div class="card-body p-4">
        <div
          class="d-flex justify-content-between align-items-start"
        >
          <div>
            <h2 class="app-title">
              Welcome, {{ user.name }}
            </h2>

            <p class="text-muted mb-0">
              Authentication is working successfully.
            </p>
          </div>

          <button
            class="btn btn-outline-danger"
            @click="logout"
          >
            Logout
          </button>
        </div>

        <hr />

        <p>
          <strong>Email:</strong>
          {{ user.email }}
        </p>

        <p>
          <strong>Contact:</strong>
          {{ user.contact }}
        </p>

        <p>
          <strong>Role:</strong>

          <span class="badge text-bg-success ms-1">
            {{ user.role }}
          </span>
        </p>

        <div class="alert alert-info mb-0">
          This is currently a test dashboard.
          It will be replaced by separate Admin,
          Staff and Trekker dashboards.
        </div>
      </div>
    </div>
  </div>
</template>


<script>
export default {
  name: "DashboardView",

  data() {
    return {
      user: {
        name: "",
        email: "",
        contact: "",
        role: "",
      },
    };
  },

  created() {
    const savedUser =
      localStorage.getItem("current_user");

    if (savedUser) {
      this.user = JSON.parse(savedUser);
    }
  },

  methods: {
    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");

      this.$router.push("/login");
    },
  },
};
</script>