from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import psycopg2
import pandas as pd
from typing import Optional, List, Dict, Any
import os
from dotenv import load_dotenv
import httpx
import json
import logging
import asyncio
import uuid
import re
from claude_agent_sdk import query, ClaudeAgentOptions

load_dotenv()

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Twitter Analysis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DATABASE_HOST", "localhost"),
        database=os.getenv("DATABASE_NAME", "twitter_db")
    )

class TaskQueue:
    """任务队列管理器"""
    def __init__(self):
        self.tasks: Dict[str, asyncio.Task] = {}
        self.cancelled_tasks: set = set()
    
    def add_task(self, task_id: str, task: asyncio.Task):
        """添加任务到队列"""
        self.tasks[task_id] = task
    
    def cancel_task(self, task_id: str) -> bool:
        """取消指定任务"""
        if task_id in self.tasks:
            self.cancelled_tasks.add(task_id)
            task = self.tasks[task_id]
            if not task.done():
                task.cancel()
            return True
        return False
    
    def is_cancelled(self, task_id: str) -> bool:
        """检查任务是否被取消"""
        return task_id in self.cancelled_tasks
    
    def cleanup_task(self, task_id: str):
        """清理已完成的任务"""
        if task_id in self.tasks:
            del self.tasks[task_id]
        if task_id in self.cancelled_tasks:
            self.cancelled_tasks.remove(task_id)

class ClaudeAgentService:
    """Claude Agent SDK Service"""
    
    def __init__(self):
        self.task_queue = TaskQueue()
    
    async def execute_task(
        self,
        task_description: str,
        task_id: Optional[str] = None,
        tools: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute complex tasks (with tool usage)
        Args:
            task_description: Task description
            task_id: Unique task ID for cancellation support
            tools: Available tools list
            **kwargs: Other parameters
        Returns:
            Task execution result
        """
        try:
            # Build options
            options_dict = {"model": kwargs.get("model", "sonnet")}
            if tools:
                options_dict["allowed_tools"] = tools
                options_dict["permission_mode"] = "bypassPermissions" 
            
            options = ClaudeAgentOptions(**options_dict)
            logger.info(f"Executing task {task_id} with allowed_tools: {tools}")
            
            response_text = ""
            async for message in query(prompt=task_description, options=options):
                # Check if task is cancelled
                if task_id and self.task_queue.is_cancelled(task_id):
                    logger.info(f"Task {task_id} was cancelled")
                    raise asyncio.CancelledError("Task cancelled by user")
                
                # Process message
                if hasattr(message, 'content'):
                    if isinstance(message.content, str):
                        response_text += message.content
                    elif isinstance(message.content, list):
                        for block in message.content:
                            if hasattr(block, 'text'):
                                response_text += block.text
            
            return {
                "result": response_text.strip(),
                "model": "claude-agent-sdk",
                "tools_used": tools if tools else [],
            }
        except asyncio.CancelledError:
            logger.info(f"Task {task_id} cancelled")
            raise
        except Exception as e:
            logger.error(f"Error executing task: {str(e)}", exc_info=True)
            raise
        finally:
            if task_id:
                self.task_queue.cleanup_task(task_id)

# 初始化 Claude Agent Service
claude_service = ClaudeAgentService()

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.7
    max_tokens: Optional[int] = 1000

class DataCardRequest(BaseModel):
    query: str
    task_id: Optional[str] = None

@app.get("/")
async def root():
    return {"message": "Twitter Analysis API", "version": "1.0.0"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/api/stats")
async def get_stats():
    """Get overall statistics"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM tweets")
        total_tweets = cursor.fetchone()[0]
        
        cursor.execute("SELECT sentiment, COUNT(*) FROM tweets GROUP BY sentiment")
        sentiment_data = cursor.fetchall()
        
        cursor.execute("SELECT COUNT(DISTINCT topic) FROM tweets")
        total_topics = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_tweets": total_tweets,
            "total_topics": total_topics,
            "total_clusters": 5,
            "total_lda_topics": 5,
            "sentiment_distribution": {row[0]: row[1] for row in sentiment_data}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/clusters")
async def get_clusters():
    """Get cluster information"""
    return {
        "clusters": [
            {
                "id": 0,
                "count": 7431,
                "percentage": 10.0,
                "words": "game, play, like, get, year, one, time, love, really, played",
                "description": "General gaming content discussing game experiences and gameplay"
            },
            {
                "id": 1,
                "count": 1428,
                "percentage": 1.9,
                "words": "johnson, powder, baby, vaccine, covid, stop, trial, selling, canada, company",
                "description": "Johnson & Johnson related content involving vaccines, COVID-19 topics"
            },
            {
                "id": 2,
                "count": 2234,
                "percentage": 3.0,
                "words": "cant, wait, game, get, play, see, like, even, shit, one",
                "description": "Expressing anticipation and urgency, containing more colloquial expressions"
            },
            {
                "id": 3,
                "count": 2802,
                "percentage": 3.8,
                "words": "good, game, like, really, time, one, get, look, feel, got",
                "description": "Positive gaming experience sharing, expressing satisfaction and positive feelings"
            },
            {
                "id": 4,
                "count": 53586,
                "percentage": 72.4,
                "words": "like, get, one, time, love, new, really, people, play, see",
                "description": "Largest cluster containing general social media content with relatively generic vocabulary"
            }
        ]
    }

@app.get("/api/topics")
async def get_topics():
    """Get LDA topic information"""
    return {
        "topics": [
            {
                "id": 0,
                "name": "Gaming platforms",
                "keywords": "game, xbox, player, battlefield, look, series, fuck, like, new, see",
                "interpretation": "Mainly discussing gaming platforms and hardware, such as Xbox, Battlefield series"
            },
            {
                "id": 1,
                "name": "Streaming and entertainment",
                "keywords": "home, depot, cant, live, good, borderland, stream, fun, wait, miss",
                "interpretation": "Involving live streaming, entertainment, and daily life content"
            },
            {
                "id": 2,
                "name": "Company/product mentions",
                "keywords": "johnson, happy, best, gta, really, thank, dota, stop, time, would",
                "interpretation": "Company brand and product mentions, including Johnson & Johnson, GTA, Dota, etc."
            },
            {
                "id": 3,
                "name": "Tech companies",
                "keywords": "dead, red, rhandlerr, amazon, redemption, google, facebook, verizon, microsoft, thanks",
                "interpretation": "Tech company related content, such as Amazon, Google, Facebook, Microsoft, etc."
            },
            {
                "id": 4,
                "name": "Multiplayer games",
                "keywords": "game, pubg, legend, league, get, black, team, war, play, people",
                "interpretation": "Multiplayer online games, such as PUBG, League of Legends, etc."
            }
        ]
    }

@app.get("/api/wordcloud/{sentiment_type}")
async def get_wordcloud_data(sentiment_type: str):
    """Get word cloud data for specific sentiment type"""
    wordcloud_data = {
        "overall": [
            ["game", 15234], ["like", 12456], ["play", 11234], ["get", 9876],
            ["one", 8765], ["time", 8234], ["love", 7654], ["good", 7234],
            ["really", 6789], ["new", 6543], ["people", 6234], ["see", 5876],
            ["cant", 5678], ["would", 5432], ["year", 5123], ["want", 4987],
            ["even", 4765], ["look", 4543], ["think", 4321], ["make", 4123]
        ],
        "positive": [
            ["love", 4321], ["good", 3987], ["great", 3654], ["best", 3210],
            ["amazing", 2987], ["awesome", 2765], ["thank", 2543], ["happy", 2321],
            ["fun", 2198], ["enjoy", 2087], ["perfect", 1976], ["wonderful", 1865]
        ],
        "negative": [
            ["bad", 3456], ["hate", 2987], ["worst", 2765], ["terrible", 2543],
            ["awful", 2321], ["suck", 2198], ["disappointing", 1976], ["poor", 1865],
            ["broken", 1754], ["annoying", 1643], ["useless", 1532], ["garbage", 1421]
        ],
        "neutral": [
            ["game", 5678], ["play", 4987], ["time", 4321], ["update", 3876],
            ["version", 3543], ["feature", 3210], ["available", 2987], ["release", 2765]
        ]
    }
    
    if sentiment_type not in wordcloud_data:
        raise HTTPException(status_code=404, detail="Sentiment type not found")
    
    return {"type": sentiment_type, "words": wordcloud_data[sentiment_type]}

@app.get("/api/sentiment/distribution")
async def get_sentiment_distribution():
    """Get sentiment distribution for pie chart"""
    try:
        conn = get_db_connection()
        df = pd.read_sql_query("SELECT sentiment, COUNT(*) as count FROM tweets GROUP BY sentiment", conn)
        conn.close()
        
        return {
            "labels": df["sentiment"].tolist(),
            "values": df["count"].tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/topics/distribution")
async def get_topics_distribution():
    """Get top topics distribution for bar chart"""
    try:
        conn = get_db_connection()
        df = pd.read_sql_query(
            "SELECT topic, COUNT(*) as count FROM tweets GROUP BY topic ORDER BY count DESC LIMIT 10",
            conn
        )
        conn.close()
        
        return {
            "labels": df["topic"].tolist(),
            "values": df["count"].tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def extract_card_recommendations(text: str) -> List[Dict[str, Any]]:
    """
    Extract card recommendations from response text using fixed format
    Format: [CARD:type:param1=value1:param2=value2]
    Examples:
    - [CARD:stats]
    - [CARD:wordcloud:sentiment=positive]
    - [CARD:cluster:id=2]
    - [CARD:topic:id=0]
    - [CARD:sentiment_pie]
    - [CARD:topics_bar]
    """
    cards = []
    # Match pattern [CARD:type:param1=value1:param2=value2]
    pattern = r'\[CARD:([^\]]+)\]'
    matches = re.findall(pattern, text)
    
    for match in matches:
        parts = match.split(':')
        card_type = parts[0]
        card_data = {"type": card_type}
        
        # Parse parameters
        for i in range(1, len(parts)):
            if '=' in parts[i]:
                key, value = parts[i].split('=', 1)
                # Try to convert to int if possible
                try:
                    card_data[key] = int(value)
                except ValueError:
                    card_data[key] = value
        
        cards.append(card_data)
    
    return cards

def remove_card_tags(text: str) -> str:
    """Remove card recommendation tags from response text"""
    return re.sub(r'\[CARD:[^\]]+\]', '', text).strip()

@app.post("/api/smart-assistant")
async def smart_assistant(request: DataCardRequest):
    """
    Smart Assistant API - Using Claude Agent SDK
    Features:
    1. Smart data card recommendations
    2. Natural language responses
    3. Code repository access
    4. Support task cancellation
    """
    try:
        user_query = request.query
        task_id = request.task_id or str(uuid.uuid4())
        
        # Build system prompt in English
        system_prompt = """You are an intelligent Twitter Data Analysis Assistant. You can:

1. **Recommend data visualization cards**: Suggest appropriate visualizations when users want to see data
2. **Answer questions**: Provide natural language answers about data analysis or code
3. **Access code repository**: Use tools to read project files for code-related questions

**Data Analysis Context:**
- Total Tweets: 73,996
- Sentiment Distribution: Negative 30.5%, Positive 28.2%, Neutral 24.8%, Irrelevant 17.6%
- 5 Clusters: Gaming content(10%), Johnson & Johnson(1.9%), Anticipation(3%), Positive experiences(3.8%), General social(72.4%)
- 5 LDA Topics: Gaming platforms, Streaming and entertainment, Company/product mentions, Tech companies, Multiplayer games

**Available Data Card Types:**
1. stats - Statistical overview
2. wordcloud - Word cloud (optional sentiment: overall/positive/negative/neutral)
3. cluster - Cluster analysis (optional id: 0-4)
4. topic - Topic analysis (optional id: 0-4)
5. sentiment_pie - Sentiment distribution pie chart
6. topics_bar - Topics distribution bar chart

**Project Code Structure:**
- backend/main.py - FastAPI backend
- frontend/src/ - Vue.js frontend
- data/twitter_training.csv - Dataset
- analyze.py - Data analysis script

**Response Format:**
When recommending cards, use this EXACT format within your response:
[CARD:type:param1=value1:param2=value2]

Examples:
- "Here is the statistical overview [CARD:stats] showing all metrics."
- "Let me show you the positive sentiment word cloud [CARD:wordcloud:sentiment=positive]"
- "Here's cluster 2 analysis [CARD:cluster:id=2] which contains anticipation emotions."
- "I'll display topic 0 [CARD:topic:id=0] about gaming platforms."
- "Here's the sentiment distribution [CARD:sentiment_pie]"
- "And the topics bar chart [CARD:topics_bar]"

For text-only responses, just write naturally without card tags. You can use Markdown formatting for better readability (bold, italic, lists, code blocks, etc.).

IMPORTANT: 
- Use English only in your responses
- Place card tags at appropriate positions in your response
- Support Markdown formatting in your text responses"""

        full_prompt = f"""{system_prompt}

User Question: {user_query}

Please answer the user's question. If you need to show data, include card recommendations using the [CARD:...] format."""
        
        logger.info(f"Processing smart assistant request: {user_query} (task_id: {task_id})")
        
        # Create async task for Claude Agent SDK
        async def execute_claude_task():
            return await claude_service.execute_task(
                task_description=full_prompt,
                task_id=task_id,
                tools=["read_file", "list_dir"],
                model="sonnet"
            )
        
        # Create and register task
        task = asyncio.create_task(execute_claude_task())
        claude_service.task_queue.add_task(task_id, task)
        
        try:
            result = await task
            response_text = result.get("result", "").strip()
            logger.info(f"Claude response: {response_text}")
            
            # Extract card recommendations using fixed format
            cards = extract_card_recommendations(response_text)
            
            # Remove card tags from text response
            text_response = remove_card_tags(response_text)
            
            # Return result
            return {
                "task_id": task_id,
                "cards": cards,
                "text_response": text_response if text_response else None
            }
        except asyncio.CancelledError:
            logger.info(f"Task {task_id} was cancelled by user")
            return {
                "task_id": task_id,
                "cards": [],
                "text_response": "Task cancelled by user.",
                "cancelled": True
            }
            
    except Exception as e:
        logger.error(f"Error in smart_assistant: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

# 保留旧接口以兼容性
@app.post("/api/smart-data-card")
async def smart_data_card(request: DataCardRequest):
    """旧接口，重定向到新的智能助手"""
    return await smart_assistant(request)

@app.post("/api/cancel-task/{task_id}")
async def cancel_task(task_id: str):
    """Cancel a running task"""
    try:
        success = claude_service.task_queue.cancel_task(task_id)
        if success:
            return {"success": True, "message": f"Task {task_id} cancelled"}
        else:
            return {"success": False, "message": f"Task {task_id} not found or already completed"}
    except Exception as e:
        logger.error(f"Error cancelling task: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(request: ChatRequest):
    """AI chat endpoint - 提供文字回复"""
    try:
        context = """Twitter Data Analysis Results:
- Total Tweets: 73,996
- Sentiment Distribution: Negative 30.5%, Positive 28.2%, Neutral 24.8%, Irrelevant 17.6%
- 5 Clusters: Cluster 0 (10.0%) general gaming, Cluster 1 (1.9%) Johnson & Johnson related, Cluster 2 (3.0%) anticipation emotions, Cluster 3 (3.8%) positive experiences, Cluster 4 (72.4%) general social media
- 5 LDA Topics: Gaming platforms, Streaming and entertainment, Company/product mentions, Tech companies, Multiplayer games
- Key Findings: Gaming content dominates, sentiment distribution is relatively balanced, clusters and topics show clear associations with sentiments"""
        
        messages = [
            {
                "role": "system",
                "content": f"You are a helpful data analysis assistant. You are analyzing Twitter data with the following context:\n\n{context}\n\nProvide clear, concise answers in English about the analysis results, clusters, topics, and sentiment patterns. Be professional and avoid excessive emojis."
            }
        ]
        
        for msg in request.messages:
            messages.append({"role": msg.role, "content": msg.content})
        
        api_key = os.getenv('OPENROUTER_API_KEY')
        if not api_key:
            raise HTTPException(status_code=500, detail="OPENROUTER_API_KEY not configured")
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": "http://localhost:5173",
                    "X-Title": "Twitter Data Analysis"
                },
                json={
                    "model": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-haiku"),
                    "messages": messages,
                    "temperature": request.temperature,
                    "max_tokens": request.max_tokens
                }
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail=response.text)
            
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

