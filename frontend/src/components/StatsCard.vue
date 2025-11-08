<template>
  <div class="data-card">
    <h4>Dataset Overview</h4>
    <div class="stat-grid">
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_tweets?.toLocaleString() || '73,996' }}</div>
        <div class="stat-label">Total Tweets</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_topics || '32' }}</div>
        <div class="stat-label">Topics</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_clusters || '5' }}</div>
        <div class="stat-label">Clusters</div>
      </div>
      <div class="stat-item">
        <div class="stat-value">{{ stats.total_lda_topics || '5' }}</div>
        <div class="stat-label">LDA Topics</div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted } from 'vue'
import { api } from '../api/client'

export default {
  name: 'StatsCard',
  props: {
    cardData: Object
  },
  setup() {
    const stats = ref({})

    onMounted(async () => {
      try {
        stats.value = await api.getStats()
      } catch (error) {
        console.error('Error loading stats:', error)
      }
    })

    return { stats }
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

.stat-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 12px;
}

.stat-item {
  padding: 12px;
  background: #0f0f0f;
  border: 1px solid #2a2a2a;
  border-radius: 6px;
  text-align: center;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 0.75rem;
  color: #888;
}
</style>

