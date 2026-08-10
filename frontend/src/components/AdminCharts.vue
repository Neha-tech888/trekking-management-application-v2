<template>
  <div class="row g-3 mb-4">
    <div class="col-md-6">
      <div class="card shadow-sm h-100">
        <div class="card-body">
          <h5>System Overview</h5>
          <div style="height: 300px;">
            <canvas ref="barChart"></canvas>
          </div>
        </div>
      </div>
    </div>

    <div class="col-md-6">
      <div class="card shadow-sm h-100">
        <div class="card-body">
          <h5>User Distribution</h5>
          <div style="height: 300px;">
            <canvas ref="pieChart"></canvas>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import Chart from "chart.js/auto";

export default {
  name: "AdminCharts",

  props: {
    statistics: {
      type: Object,
      required: true,
    },
  },

  data() {
    return {
      barChartInstance: null,
      pieChartInstance: null,
      isMounted: false,
    };
  },

  mounted() {
    this.isMounted = true;
    this.renderCharts();
  },

  beforeUnmount() {
    this.destroyCharts();
  },

  watch: {
    statistics: {
      deep: true,
      handler() {
        if (this.isMounted) {
          this.renderCharts();
        }
      },
    },
  },

  methods: {
    destroyCharts() {
      if (this.barChartInstance) {
        this.barChartInstance.destroy();
        this.barChartInstance = null;
      }

      if (this.pieChartInstance) {
        this.pieChartInstance.destroy();
        this.pieChartInstance = null;
      }
    },

    renderCharts() {
      if (!this.$refs.barChart || !this.$refs.pieChart) {
        return;
      }

      this.destroyCharts();

      const totalTreks = Number(this.statistics.total_treks) || 0;
      const totalTrekkers = Number(this.statistics.total_trekkers) || 0;
      const totalStaff = Number(this.statistics.total_staff) || 0;
      const totalBookings = Number(this.statistics.total_bookings) || 0;

      this.barChartInstance = new Chart(
        this.$refs.barChart,
        {
          type: "bar",
          data: {
            labels: [
              "Treks",
              "Trekkers",
              "Staff",
              "Bookings",
            ],
            datasets: [
              {
                label: "Total",
                data: [
                  totalTreks,
                  totalTrekkers,
                  totalStaff,
                  totalBookings,
                ],
                backgroundColor: [
                  "#198754",
                  "#0d6efd",
                  "#ffc107",
                  "#6f42c1",
                ],
              },
            ],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
              y: {
                beginAtZero: true,
                ticks: {
                  precision: 0,
                },
              },
            },
          },
        }
      );

      this.pieChartInstance = new Chart(
        this.$refs.pieChart,
        {
          type: "pie",
          data: {
            labels: ["Trekkers", "Staff"],
            datasets: [
              {
                data: [totalTrekkers, totalStaff],
                backgroundColor: [
                  "#198754",
                  "#0dcaf0",
                ],
              },
            ],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
          },
        }
      );
    },
  },
};
</script>
