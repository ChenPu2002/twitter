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

@app.post("/api/smart-assistant")
async def smart_assistant(request: DataCardRequest):
    """
    智能助手接口 - 使用 Claude Agent SDK
    可以：
    1. 智能推荐数据卡片
    2. 提供文字回复
    3. 访问代码仓库回答问题
    4. 自动决定返回内容类型
    """
    try:
        user_query = request.query
        
        # 构建系统提示
        system_prompt = """你是一个智能的 Twitter 数据分析助手。你可以：

1. **推荐数据可视化卡片**：当用户想看数据时，推荐合适的可视化卡片
2. **回答问题**：用自然语言回答用户关于数据分析或代码的问题
3. **访问代码仓库**：你可以使用工具读取项目文件来回答代码相关问题

**数据分析背景：**
- 总推文数：73,996
- 情感分布：负面 30.5%，正面 28.2%，中性 24.8%，无关 17.6%
- 5个聚类：游戏内容(10%)、强生相关(1.9%)、期待情绪(3%)、正面体验(3.8%)、一般社交(72.4%)
- 5个LDA主题：游戏平台、流媒体娱乐、公司产品、科技公司、多人游戏

**可用的数据卡片类型：**
1. stats - 统计概览
2. wordcloud - 词云（可指定情感：overall/positive/negative/neutral）
3. cluster - 聚类分析（可指定 id: 0-4）
4. topic - 主题分析（可指定 id: 0-4）
5. sentiment_pie - 情感分布饼图
6. topics_bar - 主题分布柱状图

**项目代码结构：**
- backend/main.py - FastAPI 后端
- frontend/src/ - Vue.js 前端
- data/twitter_training.csv - 数据集
- analyze.py - 数据分析脚本

**你的回复格式：**
直接用自然语言回答，如果需要推荐卡片，在回复中明确说明。例如：
- "我为你展示统计概览。" (会自动生成 stats 卡片)
- "让我展示正面情感的词云" (会自动生成 wordcloud positive 卡片)
- "这个项目使用 FastAPI 作为后端框架..." (纯文字回复)
- "我展示聚类2的分析，这个聚类主要包含..." (生成 cluster 2 卡片并解释)

不要使用 JSON 格式，直接自然对话即可。"""

        full_prompt = f"""{system_prompt}

用户提问：{user_query}

请回答用户的问题。如果需要展示数据，在你的回复中自然地提及要展示的卡片。"""
        
        logger.info(f"Processing smart assistant request: {user_query}")
        
        # 使用 Claude Agent SDK，提供文件读取工具
        result = await claude_service.execute_task(
            task_description=full_prompt,
            tools=["read_file", "list_dir"],  # 提供文件访问工具
            model="sonnet"
        )
        
        response_text = result.get("result", "").strip()
        logger.info(f"Claude response: {response_text}")
        
        # 智能解析 Claude 的回复，提取卡片推荐和文字回复
        cards = []
        text_response = response_text
        
        # 检测回复中提到的卡片类型
        response_lower = response_text.lower()
        
        # 检测统计概览
        if any(keyword in response_lower for keyword in ['统计', 'stats', '概览', 'overview', '总体']):
            cards.append({"type": "stats"})
        
        # 检测词云
        if any(keyword in response_lower for keyword in ['词云', 'wordcloud', '关键词', '高频词']):
            sentiment = "overall"
            if '正面' in response_lower or 'positive' in response_lower:
                sentiment = "positive"
            elif '负面' in response_lower or 'negative' in response_lower:
                sentiment = "negative"
            elif '中性' in response_lower or 'neutral' in response_lower:
                sentiment = "neutral"
            cards.append({"type": "wordcloud", "sentiment": sentiment})
        
        # 检测聚类
        if '聚类' in response_lower or 'cluster' in response_lower:
            # import re
            # cluster_match = re.search(r'聚类\s*(\d)|cluster\s*(\d)', response_lower)
            # if cluster_match:
            #     cluster_id = int(cluster_match.group(1) or cluster_match.group(2))
            #     cards.append({"type": "cluster", "id": cluster_id})
            # else:
            cards.append({"type": "cluster"})
        
        # 检测主题
        if ('主题' in response_lower or 'topic' in response_lower) and '聚类' not in response_lower:
            import re
            topic_match = re.search(r'主题\s*(\d)|topic\s*(\d)', response_lower)
            if topic_match:
                topic_id = int(topic_match.group(1) or topic_match.group(2))
                cards.append({"type": "topic", "id": topic_id})
            else:
                cards.append({"type": "topic"})
        
        # 检测情感分布
        if '情感分布' in response_lower or 'sentiment distribution' in response_lower or '饼图' in response_lower:
            cards.append({"type": "sentiment_pie"})
        
        # 检测主题分布柱状图
        if '主题分布' in response_lower or 'topics distribution' in response_lower or '柱状图' in response_lower or 'bar chart' in response_lower:
            cards.append({"type": "topics_bar"})
        
        # 返回结果
        return {
            "cards": cards,
            "text_response": text_response if text_response else None
        }
            
    except Exception as e:
        logger.error(f"Error in smart_assistant: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

# 保留旧接口以兼容性
@app.post("/api/smart-data-card")
async def smart_data_card(request: DataCardRequest):
    """旧接口，重定向到新的智能助手"""
    return await smart_assistant(request)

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

