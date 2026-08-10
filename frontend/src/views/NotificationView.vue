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
      <h2>Notifications</h2>
      <p class="text-muted">Background export completion and upcoming trek reminders appear here.</p>

      <div v-if="errorMessage" class="alert alert-danger">{{ errorMessage }}</div>
      <div v-if="notifications.length === 0" class="alert alert-light border">No notifications available.</div>

      <div v-for="notification in notifications" :key="notification.id" class="card shadow-sm mb-3">
        <div class="card-body d-flex justify-content-between align-items-center gap-3">
          <div>
            <span v-if="!notification.is_read" class="badge bg-primary me-2">New</span>
            {{ notification.message }}
          </div>
          <button
            v-if="!notification.is_read"
            class="btn btn-outline-secondary btn-sm"
            @click="markRead(notification)"
          >
            Mark Read
          </button>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import api from "../services/api";

export default {
  name: "NotificationView",
  data() {
    return { notifications: [], errorMessage: "" };
  },
  created() {
    this.loadNotifications();
  },
  methods: {
    async loadNotifications() {
      try {
        const response = await api.get("/trekker/notifications");
        this.notifications = response.data.notifications;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to load notifications.";
      }
    },
    async markRead(notification) {
      try {
        await api.put(`/trekker/notifications/${notification.id}/read`);
        notification.is_read = true;
      } catch (error) {
        this.errorMessage = error.response?.data?.message || "Unable to update notification.";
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
