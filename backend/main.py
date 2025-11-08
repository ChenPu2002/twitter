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

class ClaudeAgentService:
    """Claude Agent SDK 服务类"""
    
    async def execute_task(
        self,
        task_description: str,
        tools: Optional[List[str]] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        执行复杂任务（可以使用工具）
        Args:
            task_description: 任务描述
            tools: 可用工具列表
            **kwargs: 其他参数
        Returns:
            任务执行结果
        """
        try:
            # 构建选项，只在有工具时才传递 allowed_tools
            options_dict = {"model": kwargs.get("model", "sonnet")}
            if tools:
                options_dict["allowed_tools"] = tools
                # 自动接受文件编辑操作
                options_dict["permission_mode"] = "bypassPermissions" 
            
            options = ClaudeAgentOptions(**options_dict)
            logger.info(f"Executing task with allowed_tools: {tools}")
            # 使用 query 执行任务，遍历所有消息
            response_text = ""
            async for message in query(prompt=task_description, options=options):
                # 处理消息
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
        except Exception as e:
            logger.error(f"Error executing task: {str(e)}", exc_info=True)
            raise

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

@app.post("/api/smart-data-card")
async def smart_data_card(request: DataCardRequest):
    """
    使用 Claude Agent SDK 智能判断应该展示哪些数据卡片
    根据用户的查询和可用的 API 端点智能推荐
    """
    try:
        # 定义可用的数据卡片类型和对应的 API 端点
        available_endpoints = """
可用的数据端点和卡片类型：

1. **统计概览卡片** (stats)
   - 端点：GET /api/stats
   - 展示：总推文数、主题数、聚类数、情感分布等整体统计信息
   - 适用查询：概览、统计、总体数据、summary、overview 等

2. **词云卡片** (wordcloud)
   - 端点：GET /api/wordcloud/{sentiment_type}
   - 参数：sentiment_type 可以是 "overall"、"positive"、"negative"、"neutral"
   - 展示：不同情感类型的高频词汇云图
   - 适用查询：词云、关键词、word cloud、正面词汇、负面词汇等

3. **聚类分析卡片** (cluster)
   - 端点：GET /api/clusters
   - 展示：5个聚类的详细信息（词汇、描述、数量、占比）
   - 适用查询：聚类、cluster、分组、类别分析等
   - 可以指定具体聚类ID：{"type": "cluster", "id": 0-4}

4. **主题分析卡片** (topic)
   - 端点：GET /api/topics
   - 展示：LDA主题分析结果（5个主题的关键词和解释）
   - 适用查询：主题、topic、LDA、主题建模等
   - 可以指定具体主题ID：{"type": "topic", "id": 0-4}

5. **情感分布饼图** (sentiment_pie)
   - 端点：GET /api/sentiment/distribution
   - 展示：情感分布的饼图
   - 适用查询：情感分布、sentiment distribution、饼图、pie chart 等

6. **主题分布柱状图** (topics_bar)
   - 端点：GET /api/topics/distribution
   - 展示：Top 10 主题的分布柱状图
   - 适用查询：主题分布、柱状图、bar chart、热门主题等

返回格式要求：
你必须返回一个 JSON 对象，格式为：
{
    "cards": [
        {"type": "stats"},
        {"type": "wordcloud", "sentiment": "positive"},
        {"type": "cluster", "id": 0},
        {"type": "topic", "id": 1},
        {"type": "sentiment_pie"},
        {"type": "topics_bar"}
    ]
}

用户查询："""
        
        user_query = request.query
        
        # 构建完整的 prompt
        prompt = f"""{available_endpoints}
"{user_query}"

请根据用户的查询，智能判断应该推荐哪些数据卡片。返回一个 JSON 对象，只包含 cards 数组。
不要添加任何解释，只返回纯 JSON 格式的结果。"""
        
        logger.info(f"Processing smart data card request: {user_query}")
        
        # 使用 Claude Agent SDK 执行任务
        result = await claude_service.execute_task(
            task_description=prompt,
            model="sonnet"
        )
        
        response_text = result.get("result", "")
        logger.info(f"Claude response: {response_text}")
        
        # 解析 JSON 响应
        # 尝试提取 JSON 对象
        import re
        json_match = re.search(r'\{[\s\S]*"cards"[\s\S]*\}', response_text)
        if json_match:
            json_str = json_match.group(0)
            cards_data = json.loads(json_str)
            return cards_data
        else:
            # 如果没有找到 JSON，返回默认的统计卡片
            logger.warning("Could not parse JSON from Claude response, returning default stats card")
            return {"cards": [{"type": "stats"}]}
            
    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {str(e)}")
        # 返回默认的统计卡片
        return {"cards": [{"type": "stats"}]}
    except Exception as e:
        logger.error(f"Error in smart_data_card: {str(e)}", exc_info=True)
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
        
        async with httpx.AsyncClient() as client:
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
                },
                timeout=30.0
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail=response.text)
            
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

