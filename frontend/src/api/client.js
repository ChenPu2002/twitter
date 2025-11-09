import axios from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 120000,  // 120 秒超时
  headers: {
    'Content-Type': 'application/json'
  }
})

export const api = {
  async getStats() {
    const response = await apiClient.get('/stats')
    return response.data
  },

  async getClusters() {
    const response = await apiClient.get('/clusters')
    return response.data
  },

  async getTopics() {
    const response = await apiClient.get('/topics')
    return response.data
  },

  async getWordCloudData(sentimentType = 'overall') {
    const response = await apiClient.get(`/wordcloud/${sentimentType}`)
    return response.data
  },

  async getSentimentDistribution() {
    const response = await apiClient.get('/sentiment/distribution')
    return response.data
  },

  async getTopicsDistribution() {
    const response = await apiClient.get('/topics/distribution')
    return response.data
  },

  async chat(messages, temperature = 0.7, maxTokens = 1000) {
    const response = await apiClient.post('/chat', {
      messages,
      temperature,
      max_tokens: maxTokens
    })
    return response.data
  },

  async getDataCard(query, taskId = null) {
    const response = await apiClient.post('/smart-data-card', { 
      query,
      task_id: taskId 
    })
    return response.data
  },

  async cancelTask(taskId) {
    const response = await apiClient.post(`/cancel-task/${taskId}`)
    return response.data
  }
}

export default apiClient

