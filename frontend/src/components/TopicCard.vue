<template>
  <div class="data-card">
    <h4 v-if="topic">Topic {{ topic.id }}: {{ topic.name }}</h4>
    <h4 v-else>LDA Topic Modeling Results</h4>
    
    <div v-if="topic" class="topic-item">
      <h5>Keywords</h5>
      <p>{{ topic.keywords }}</p>
      <h5 style="margin-top: 12px;">Interpretation</h5>
      <p>{{ topic.interpretation }}</p>
    </div>
    
    <div v-else>
      <div v-for="t in topics" :key="t.id" class="topic-item">
        <h5>Topic {{ t.id }}: {{ t.name }}</h5>
        <p><strong>Keywords:</strong> {{ t.keywords }}</p>
        <p><strong>Interpretation:</strong> {{ t.interpretation }}</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { api } from '../api/client'

export default {
  name: 'TopicCard',
  props: {
    cardData: Object
  },
  setup(props) {
    const topics = ref([])

    const topic = computed(() => {
      if (props.cardData?.id !== undefined) {
        return topics.value.find(t => t.id === props.cardData.id)
      }
      return null
    })

    onMounted(async () => {
      try {
        const data = await api.getTopics()
        topics.value = data.topics
      } catch (error) {
        console.error('Error loading topics:', error)
      }
    })

    return { topics, topic }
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

.topic-item {
  margin-top: 12px;
  padding: 12px;
  background: #0f0f0f;
  border-left: 3px solid #2563eb;
  border-radius: 4px;
}

.topic-item h5 {
  font-size: 0.875rem;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 8px;
}

.topic-item p {
  font-size: 0.8125rem;
  color: #aaa;
  line-height: 1.5;
  margin-top: 4px;
}
</style>

