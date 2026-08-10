<template>
  <div>
    <nav class="navbar navbar-expand-lg bg-white border-bottom">
      <div class="container">
        <router-link to="/admin/dashboard" class="navbar-brand fw-bold text-success">TMA Admin</router-link>
        <div class="d-flex gap-2 flex-wrap">
          <router-link to="/admin/dashboard" class="btn btn-outline-success btn-sm">Dashboard</router-link>
          <router-link to="/admin/staff" class="btn btn-outline-success btn-sm">Trek Staff</router-link>
          <router-link to="/admin/treks" class="btn btn-outline-success btn-sm">Treks</router-link>
          <router-link to="/admin/bookings" class="btn btn-outline-success btn-sm">Bookings</router-link>
          <router-link to="/admin/reports" class="btn btn-outline-success btn-sm">Reports</router-link>
          <button class="btn btn-outline-danger btn-sm" @click="logout">Logout</button>
        </div>
      </div>
    </nav>

    <main class="container py-4">
      <h2>Manage Users</h2>

      <div class="card shadow-sm mt-3 mb-4">
        <div class="card-body">
          <form class="row g-2" @submit.prevent="loadUsers">
            <div class="col-md-8">
              <input
                v-model.trim="searchQuery"
                class="form-control"
                placeholder="Search by user ID, name, email or role"
              />
            </div>
            <div class="col-md-4 d-flex gap-2">
              <button class="btn btn-success" type="submit">Search</button>
              <button class="btn btn-secondary" type="button" @click="clearSearch">Clear</button>
            </div>
          </form>
        </div>
      </div>

      <div v-if="loading" class="alert alert-info">Loading users...</div>
      <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>
      <div v-if="successMessage" class="alert alert-success">{{ successMessage }}</div>

      <div class="table-responsive">
        <table v-if="users.length > 0" class="table table-bordered align-middle">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Account</th>
              <th>Blacklist</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.id }}</td>
              <td>{{ user.name }}</td>
              <td>{{ user.email }}</td>
              <td>{{ user.role }}</td>
              <td>
                <span v-if="user.is_active" class="badge bg-success">Active</span>
                <span v-else class="badge bg-danger">Blocked</span>
              </td>
              <td>
                <span v-if="user.is_blacklisted" class="badge bg-dark">Blacklisted</span>
                <span v-else class="badge bg-secondary">No</span>
              </td>
              <td>
                <span v-if="user.role === 'admin'" class="text-muted">Protected Admin</span>
                <div v-else class="d-flex gap-2 flex-wrap">
                  <button
                    v-if="user.is_active"
                    class="btn btn-danger btn-sm"
                    @click="changeAccountStatus(user, 'block')"
                  >Block</button>
                  <button
                    v-else
                    class="btn btn-success btn-sm"
                    @click="changeAccountStatus(user, 'unblock')"
                  >Unblock</button>

                  <button
                    v-if="!user.is_blacklisted"
                    class="btn btn-dark btn-sm"
                    @click="changeBlacklist(user, 'blacklist')"
                  >Blacklist</button>
                  <button
                    v-else
                    class="btn btn-outline-dark btn-sm"
                    @click="changeBlacklist(user, 'unblacklist')"
                  >Remove Blacklist</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="users.length === 0 && !loading" class="alert alert-light border">No users found.</div>
    </main>
  </div>
</template>

<script>
import api from "../services/api";

export default {
  name: "AdminUsersView",
  data() {
    return {
      users: [],
      searchQuery: "",
      loading: false,
      errorMessage: "",
      successMessage: "",
    };
  },
  created() {
    this.loadUsers();
  },
  methods: {
    async loadUsers() {
      this.errorMessage = "";
      try {
        this.loading = true;
        const response = await api.get("/admin/users", {
          params: this.searchQuery ? { q: this.searchQuery } : {},
        });
        this.users = response.data.users;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load users.";
      } finally {
        this.loading = false;
      }
    },
    async changeAccountStatus(user, action) {
      this.errorMessage = "";
      this.successMessage = "";
      try {
        const response = await api.put(`/admin/users/${user.id}/${action}`);
        this.successMessage = response.data.message;
        await this.loadUsers();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to update account.";
      }
    },
    async changeBlacklist(user, action) {
      this.errorMessage = "";
      this.successMessage = "";
      try {
        const response = await api.put(`/admin/users/${user.id}/${action}`);
        this.successMessage = response.data.message;
        await this.loadUsers();
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to update blacklist status.";
      }
    },
    clearSearch() {
      this.searchQuery = "";
      this.loadUsers();
    },
    logout() {
      localStorage.removeItem("access_token");
      localStorage.removeItem("current_user");
      this.$router.push("/login");
    },
  },
};
</script>
