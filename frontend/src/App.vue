<template>
  <div class="app-container">
    <header class="header">
      <h1>Twitter Data Analysis Platform</h1>
      <p>AI-Powered Data Insights and Visualization</p>
    </header>
    
    <div class="main-container">
      <div class="chat-section">
        <div class="chat-messages" ref="chatMessages">
          <div class="message assistant">
            <div class="message-avatar">AI</div>
            <div class="message-content">
              <p>Welcome to the Twitter Data Analysis Platform. I can help you explore insights from 73,996 tweets analyzed using NLP techniques including clustering, topic modeling, and sentiment analysis.</p>
              <p style="margin-top: 12px;">You can ask me about:</p>
              <ul style="margin-top: 8px; padding-left: 20px; color: #aaa;">
                <li>Analysis results and visualizations</li>
                <li>Cluster characteristics and distributions</li>
                <li>Topic modeling findings</li>
                <li>Sentiment patterns and trends</li>
                <li>Data insights and recommendations</li>
              </ul>
              <div class="suggestions">
                <button class="suggestion-chip" @click="sendSuggestion('Show me the overview statistics')">Show overview statistics</button>
                <button class="suggestion-chip" @click="sendSuggestion('Generate word cloud')">Generate word cloud</button>
                <button class="suggestion-chip" @click="sendSuggestion('Show sentiment distribution')">Sentiment pie chart</button>
                <button class="suggestion-chip" @click="sendSuggestion('Show top topics bar chart')">Topics bar chart</button>
              </div>
            </div>
          </div>

          <div v-for="(msg, idx) in messages" :key="idx" :class="['message', msg.role]">
            <div class="message-avatar">{{ msg.role === 'user' ? 'U' : 'AI' }}</div>
            <div class="message-content">
              <div v-html="formatMessage(msg.content)"></div>
              
              <div v-if="msg.cards && msg.cards.length > 0" class="cards-container">
                <component 
                  v-for="(card, cardIdx) in msg.cards" 
                  :key="cardIdx"
                  :is="getCardComponent(card.type)" 
                  :card-data="card"
                />
              </div>
            </div>
          </div>

          <div v-if="loading" class="message assistant">
            <div class="message-avatar">AI</div>
            <div class="message-content">
              <div class="loading-indicator">
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
                <span style="margin-left: 8px;">Analyzing...</span>
              </div>
            </div>
          </div>
        </div>

        <div class="chat-input-container">
          <div class="chat-input-wrapper">
            <textarea
              v-model="userInput"
              @keydown.enter.exact.prevent="sendMessage"
              @keydown.shift.enter.exact="userInput += '\n'"
              @input="autoResize"
              class="chat-input"
              placeholder="Ask about the analysis results..."
              rows="1"
              ref="chatInput"
              :disabled="loading"
            ></textarea>
            <button @click="sendMessage" class="send-button" :disabled="loading || !userInput.trim()">
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, nextTick, onMounted } from 'vue'
import { api } from './api/client'
import StatsCard from './components/StatsCard.vue'
import ClusterCard from './components/ClusterCard.vue'
import TopicCard from './components/TopicCard.vue'
import WordCloudCard from './components/WordCloudCard.vue'
import SentimentPieCard from './components/SentimentPieCard.vue'
import TopicsBarCard from './components/TopicsBarCard.vue'

export default {
  name: 'App',
  components: {
    StatsCard,
    ClusterCard,
    TopicCard,
    WordCloudCard,
    SentimentPieCard,
    TopicsBarCard
  },
  setup() {
    const userInput = ref('')
    const messages = ref([])
    const loading = ref(false)
    const chatMessages = ref(null)
    const chatInput = ref(null)

    const formatMessage = (content) => {
      return content.replace(/\n/g, '<br>')
    }

    const getCardComponent = (type) => {
      const mapping = {
        'stats': 'StatsCard',
        'cluster': 'ClusterCard',
        'clusters': 'ClusterCard',
        'topic': 'TopicCard',
        'topics': 'TopicCard',
        'wordcloud': 'WordCloudCard',
        'sentiment_pie': 'SentimentPieCard',
        'topics_bar': 'TopicsBarCard'
      }
      return mapping[type] || 'StatsCard'
    }

    const scrollToBottom = () => {
      nextTick(() => {
        if (chatMessages.value) {
          chatMessages.value.scrollTop = chatMessages.value.scrollHeight
        }
      })
    }

    const autoResize = () => {
      const input = chatInput.value
      if (input) {
        input.style.height = 'auto'
        input.style.height = Math.min(input.scrollHeight, 120) + 'px'
      }
    }

    const sendSuggestion = (text) => {
      userInput.value = text
      sendMessage()
    }

    const sendMessage = async () => {
      if (!userInput.value.trim() || loading.value) return

      const userMessage = userInput.value.trim()
      messages.value.push({ role: 'user', content: userMessage })
      userInput.value = ''
      loading.value = true

      scrollToBottom()

      try {
        const cardResponse = await api.getDataCard(userMessage)
        
        const chatMessages = messages.value.map(msg => ({
          role: msg.role,
          content: msg.content
        }))
        
        const response = await api.chat(chatMessages)
        const assistantMessage = response.choices[0].message.content

        messages.value.push({
          role: 'assistant',
          content: assistantMessage,
          cards: cardResponse.cards || []
        })
      } catch (error) {
        console.error('Error:', error)
        messages.value.push({
          role: 'assistant',
          content: 'Sorry, an error occurred: ' + error.message
        })
      } finally {
        loading.value = false
        scrollToBottom()
      }
    }

    onMounted(() => {
      scrollToBottom()
    })

    return {
      userInput,
      messages,
      loading,
      chatMessages,
      chatInput,
      formatMessage,
      getCardComponent,
      sendSuggestion,
      sendMessage,
      autoResize
    }
  }
}
</script>

<style scoped>
.app-container {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  padding: 24px 32px;
  border-bottom: 1px solid #1a1a1a;
  background: #0f0f0f;
}

.header h1 {
  font-size: 1.5rem;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 4px;
}

.header p {
  font-size: 0.875rem;
  color: #888;
}

.main-container {
  flex: 1;
  display: flex;
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  padding: 24px;
  gap: 24px;
  height: calc(100vh - 120px);
  overflow: hidden;
}

.chat-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #0f0f0f;
  border: 1px solid #1a1a1a;
  border-radius: 12px;
  overflow: hidden;
  height: 100%;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-height: 0;
}

.message {
  display: flex;
  gap: 12px;
  max-width: 85%;
  animation: fadeIn 0.3s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.message.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.message-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 0.875rem;
}

.message.user .message-avatar {
  background: #2563eb;
  color: white;
}

.message.assistant .message-avatar {
  background: #1a1a1a;
  color: #888;
  border: 1px solid #2a2a2a;
}

.message-content {
  flex: 1;
  background: #1a1a1a;
  border: 1px solid #2a2a2a;
  padding: 16px;
  border-radius: 12px;
  line-height: 1.6;
  color: #e0e0e0;
}

.message.user .message-content {
  background: #2563eb;
  border-color: #2563eb;
  color: white;
}

.cards-container {
  margin-top: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.suggestions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
}

.suggestion-chip {
  padding: 6px 12px;
  background: #1a1a1a;
  border: 1px solid #2a2a2a;
  border-radius: 16px;
  font-size: 0.8125rem;
  color: #aaa;
  cursor: pointer;
  transition: all 0.2s;
}

.suggestion-chip:hover {
  background: #2a2a2a;
  border-color: #2563eb;
  color: #e0e0e0;
}

.chat-input-container {
  padding: 20px 24px;
  border-top: 1px solid #1a1a1a;
  background: #0f0f0f;
}

.chat-input-wrapper {
  display: flex;
  gap: 12px;
  align-items: flex-end;
}

.chat-input {
  flex: 1;
  background: #1a1a1a;
  border: 1px solid #2a2a2a;
  border-radius: 12px;
  padding: 12px 16px;
  color: #e0e0e0;
  font-size: 0.9375rem;
  font-family: inherit;
  resize: none;
  min-height: 48px;
  max-height: 120px;
  outline: none;
  transition: border-color 0.2s;
}

.chat-input:focus {
  border-color: #2563eb;
}

.chat-input::placeholder {
  color: #666;
}

.send-button {
  padding: 12px 24px;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 12px;
  font-size: 0.9375rem;
  font-weight: 500;
  cursor: pointer;
  transition: background 0.2s;
  min-width: 80px;
}

.send-button:hover:not(:disabled) {
  background: #1d4ed8;
}

.send-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading-indicator {
  display: inline-flex;
  gap: 4px;
  align-items: center;
  color: #888;
  font-size: 0.875rem;
}

.loading-dot {
  width: 6px;
  height: 6px;
  background: #888;
  border-radius: 50%;
  animation: bounce 1.4s infinite ease-in-out;
}

.loading-dot:nth-child(1) { animation-delay: -0.32s; }
.loading-dot:nth-child(2) { animation-delay: -0.16s; }

@keyframes bounce {
  0%, 80%, 100% { transform: scale(0); }
  40% { transform: scale(1); }
}
</style>

