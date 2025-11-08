<template>
  <div class="data-card">
    <h4>Top 10 Topics Distribution</h4>
    <canvas ref="barCanvas" width="600" height="400"></canvas>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { api } from '../api/client'
import { Chart, BarElement, BarController, CategoryScale, LinearScale, Tooltip, Legend } from 'chart.js'

Chart.register(BarElement, BarController, CategoryScale, LinearScale, Tooltip, Legend)

export default {
  name: 'TopicsBarCard',
  props: {
    cardData: Object
  },
  setup() {
    const barCanvas = ref(null)
    let chartInstance = null

    onMounted(async () => {
      try {
        const data = await api.getTopicsDistribution()
        
        if (barCanvas.value) {
          const ctx = barCanvas.value.getContext('2d')
          
          chartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
              labels: data.labels,
              datasets: [{
                label: 'Tweet Count',
                data: data.values,
                backgroundColor: '#2563eb',
                borderColor: '#1d4ed8',
                borderWidth: 1
              }]
            },
            options: {
              indexAxis: 'y',
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                legend: {
                  display: false
                },
                tooltip: {
                  backgroundColor: '#1a1a1a',
                  titleColor: '#e0e0e0',
                  bodyColor: '#e0e0e0',
                  borderColor: '#2a2a2a',
                  borderWidth: 1
                }
              },
              scales: {
                x: {
                  grid: {
                    color: '#2a2a2a'
                  },
                  ticks: {
                    color: '#888'
                  }
                },
                y: {
                  grid: {
                    color: '#2a2a2a'
                  },
                  ticks: {
                    color: '#888',
                    font: {
                      size: 11
                    }
                  }
                }
              }
            }
          })
        }
      } catch (error) {
        console.error('Error loading topics distribution:', error)
      }
    })

    return { barCanvas }
  }
}
</script>

<style scoped>
.data-card {
  margin-top: 12px;
  padding: 16px;
  background: #0a0a0a;
  border: 1px solid #2a2a2a;
  border-radius: 8px;
}

.data-card h4 {
  font-size: 0.875rem;
  font-weight: 600;
  color: #888;
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

canvas {
  max-height: 400px;
}
</style>

