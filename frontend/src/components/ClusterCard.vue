<template>
  <div class="data-card">
    <h4 v-if="cluster">Cluster {{ cluster.id }} ({{ cluster.count?.toLocaleString() }} tweets, {{ cluster.percentage }}%)</h4>
    <h4 v-else>K-means Clustering Results</h4>
    
    <div v-if="cluster" class="cluster-item">
      <h5>Feature Words</h5>
      <p>{{ cluster.words }}</p>
      <h5 style="margin-top: 12px;">Characteristics</h5>
      <p>{{ cluster.description }}</p>
    </div>
    
    <div v-else>
      <div v-for="c in clusters" :key="c.id" class="cluster-item">
        <h5>Cluster {{ c.id }} ({{ c.count?.toLocaleString() }}, {{ c.percentage }}%)</h5>
        <p><strong>Words:</strong> {{ c.words }}</p>
        <p><strong>Description:</strong> {{ c.description }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api/client'

export default {
  name: 'ClusterCard',
  props: {
    cardData: Object
  },
  setup(props) {
    const clusters = ref([])

    const cluster = computed(() => {
      if (props.cardData?.id !== undefined) {
        return clusters.value.find(c => c.id === props.cardData.id)
      }
      return null
    })

    onMounted(async () => {
      try {
        const data = await api.getClusters()
        clusters.value = data.clusters
      } catch (error) {
        console.error('Error loading clusters:', error)
      }
    })

    return { clusters, cluster }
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

.cluster-item {
  margin-top: 12px;
  padding: 12px;
  background: #0f0f0f;
  border-left: 3px solid #2563eb;
  border-radius: 4px;
}

.cluster-item h5 {
  font-size: 0.875rem;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 8px;
}

.cluster-item p {
  font-size: 0.8125rem;
  color: #aaa;
  line-height: 1.5;
  margin-top: 4px;
}
</style>

