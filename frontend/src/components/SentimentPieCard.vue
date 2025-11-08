<template>
  <div class="data-card">
    <h4>Sentiment Distribution</h4>
    <canvas ref="pieCanvas" width="400" height="300"></canvas>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { api } from '../api/client'
import { Chart, ArcElement, Tooltip, Legend, PieController } from 'chart.js'

Chart.register(ArcElement, Tooltip, Legend, PieController)

export default {
  name: 'SentimentPieCard',
  props: {
    cardData: Object
  },
  setup() {
    const pieCanvas = ref(null)
    let chartInstance = null

    onMounted(async () => {
      try {
        const data = await api.getSentimentDistribution()
        
        if (pieCanvas.value) {
          const ctx = pieCanvas.value.getContext('2d')
          
          chartInstance = new Chart(ctx, {
            type: 'pie',
            data: {
              labels: data.labels,
              datasets: [{
                data: data.values,
                backgroundColor: [
                  '#ef4444',
                  '#22c55e',
                  '#6b7280',
                  '#f59e0b'
                ],
                borderColor: '#1a1a1a',
                borderWidth: 2
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                legend: {
                  position: 'bottom',
                  labels: {
                    color: '#e0e0e0',
                    font: {
                      size: 12
                    },
                    padding: 15
                  }
                },
                tooltip: {
                  backgroundColor: '#1a1a1a',
                  titleColor: '#e0e0e0',
                  bodyColor: '#e0e0e0',
                  borderColor: '#2a2a2a',
                  borderWidth: 1
                }
              }
            }
          })
        }
      } catch (error) {
        console.error('Error loading sentiment distribution:', error)
      }
    })

    return { pieCanvas }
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
  max-height: 300px;
}
</style>

