<template>
  <div class="data-card">
    <h4>{{ title }} Word Cloud</h4>
    <canvas ref="wordcloudCanvas" width="700" height="400" class="wordcloud-canvas"></canvas>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from '../api/client'

export default {
  name: 'WordCloudCard',
  props: {
    cardData: Object
  },
  setup(props) {
    const wordcloudCanvas = ref(null)
    const words = ref([])

    const title = computed(() => {
      const sentiment = props.cardData?.sentiment || 'overall'
      return sentiment.charAt(0).toUpperCase() + sentiment.slice(1)
    })

    const generateWordCloud = () => {
      if (!wordcloudCanvas.value || words.value.length === 0) return

      try {
        const canvas = wordcloudCanvas.value
        const ctx = canvas.getContext('2d')
        
        ctx.fillStyle = '#0a0a0a'
        ctx.fillRect(0, 0, canvas.width, canvas.height)

        const maxCount = Math.max(...words.value.map(w => w[1]))
        const minCount = Math.min(...words.value.map(w => w[1]))
        
        const colors = ['#3b82f6', '#60a5fa', '#93c5fd', '#2563eb', '#1d4ed8', '#dbeafe']
        
        const sortedWords = [...words.value].sort((a, b) => b[1] - a[1]).slice(0, 40)
        
        const placed = []
        
        sortedWords.forEach((word, idx) => {
          const scale = (word[1] - minCount) / (maxCount - minCount)
          const fontSize = Math.max(14, 16 + scale * 36)
          
          ctx.font = `600 ${fontSize}px -apple-system, BlinkMacSystemFont, Segoe UI, Roboto`
          ctx.fillStyle = colors[idx % colors.length]
          
          const metrics = ctx.measureText(word[0])
          const width = metrics.width
          const height = fontSize
          
          let x, y, attempts = 0, placed_flag = false
          const maxAttempts = 50
          
          while (attempts < maxAttempts && !placed_flag) {
            if (idx === 0) {
              x = (canvas.width - width) / 2
              y = canvas.height / 2
            } else {
              const angle = (attempts / maxAttempts) * Math.PI * 2
              const radius = 50 + attempts * 8
              x = canvas.width / 2 + Math.cos(angle) * radius - width / 2
              y = canvas.height / 2 + Math.sin(angle) * radius
            }
            
            let overlap = false
            for (const p of placed) {
              if (!(x + width + 10 < p.x || x > p.x + p.width + 10 ||
                    y + height + 5 < p.y || y > p.y + p.height + 5)) {
                overlap = true
                break
              }
            }
            
            if (!overlap && x > 0 && y > 0 && x + width < canvas.width && y + height < canvas.height) {
              ctx.fillText(word[0], x, y)
              placed.push({ x, y, width, height })
              placed_flag = true
            }
            
            attempts++
          }
        })
      } catch (error) {
        console.error('Error generating word cloud:', error)
      }
    }

    onMounted(async () => {
      try {
        const sentiment = props.cardData?.sentiment || 'overall'
        const data = await api.getWordCloudData(sentiment)
        words.value = data.words
        
        setTimeout(() => {
          generateWordCloud()
        }, 100)
      } catch (error) {
        console.error('Error loading word cloud data:', error)
      }
    })

    return { wordcloudCanvas, title }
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

.wordcloud-canvas {
  width: 100%;
  height: auto;
  border-radius: 6px;
  background: #0a0a0a;
}
</style>

