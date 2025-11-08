# 智能数据卡片推荐 API 使用文档

## 概述

本项目已升级为使用 **Claude Agent SDK** 来实现智能数据卡片推荐功能。不再使用简单的关键词匹配，而是通过本地 Claude 来理解用户意图并智能推荐合适的数据卡片。

## 主要变更

### ✅ 新增功能

- **智能数据卡片推荐接口**: `POST /api/smart-data-card`
  - 使用 Claude Agent SDK 理解用户查询
  - 智能判断应该展示哪些数据卡片
  - 支持复杂查询和自然语言理解

### ❌ 已删除接口

- `POST /api/data-card` - 旧的关键词匹配接口
- `POST /api/chat` - 旧的 OpenRouter 聊天接口

## 新接口详情

### POST /api/smart-data-card

**描述**: 根据用户查询智能推荐数据卡片

**请求体**:
```json
{
  "query": "用户查询内容"
}
```

**响应示例**:
```json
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
```

## 可用的数据卡片类型

| 卡片类型 | 参数 | 描述 | 对应端点 |
|---------|------|------|---------|
| `stats` | - | 统计概览（总推文数、主题数、聚类数等） | `GET /api/stats` |
| `wordcloud` | `sentiment` | 词云图（overall/positive/negative/neutral） | `GET /api/wordcloud/{sentiment_type}` |
| `cluster` | `id` (可选) | 聚类分析（可指定 0-4） | `GET /api/clusters` |
| `topic` | `id` (可选) | LDA 主题分析（可指定 0-4） | `GET /api/topics` |
| `sentiment_pie` | - | 情感分布饼图 | `GET /api/sentiment/distribution` |
| `topics_bar` | - | Top 10 主题柱状图 | `GET /api/topics/distribution` |

## 使用示例

### 示例 1: 查看统计概览

**请求**:
```bash
curl -X POST http://localhost:8000/api/smart-data-card \
  -H "Content-Type: application/json" \
  -d '{"query": "显示整体统计数据"}'
```

**响应**:
```json
{
  "cards": [
    {"type": "stats"}
  ]
}
```

### 示例 2: 查看正面情感词云

**请求**:
```bash
curl -X POST http://localhost:8000/api/smart-data-card \
  -H "Content-Type: application/json" \
  -d '{"query": "给我看看正面情感的词云"}'
```

**响应**:
```json
{
  "cards": [
    {"type": "wordcloud", "sentiment": "positive"}
  ]
}
```

### 示例 3: 综合查询

**请求**:
```bash
curl -X POST http://localhost:8000/api/smart-data-card \
  -H "Content-Type: application/json" \
  -d '{"query": "我想看整体概况、聚类分析和情感分布"}'
```

**响应**:
```json
{
  "cards": [
    {"type": "stats"},
    {"type": "cluster"},
    {"type": "sentiment_pie"}
  ]
}
```

### 示例 4: 指定特定聚类

**请求**:
```bash
curl -X POST http://localhost:8000/api/smart-data-card \
  -H "Content-Type: application/json" \
  -d '{"query": "显示聚类 2 的详细信息"}'
```

**响应**:
```json
{
  "cards": [
    {"type": "cluster", "id": 2}
  ]
}
```

## 技术架构

### ClaudeAgentService

新增的 `ClaudeAgentService` 类封装了 Claude Agent SDK 的调用逻辑：

```python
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
```

### 工作流程

1. **接收用户查询**: 前端发送用户的自然语言查询
2. **构建 Prompt**: 包含所有可用的数据端点和卡片类型信息
3. **调用 Claude**: 通过 Claude Agent SDK 让 Claude 理解查询意图
4. **解析响应**: 提取 JSON 格式的卡片推荐结果
5. **返回结果**: 返回推荐的卡片列表给前端

## 依赖项

已更新 `pyproject.toml`，新增依赖：

```toml
dependencies = [
    "fastapi>=0.104.0",
    "uvicorn[standard]>=0.24.0",
    "psycopg2-binary>=2.9.9",
    "pandas>=2.1.3",
    "python-dotenv>=1.0.0",
    "httpx>=0.25.0",
    "pydantic>=2.5.0",
    "claude-agent-sdk>=0.1.0",  # 新增
]
```

## 安装和运行

### 1. 安装依赖

使用 uv（推荐）:
```bash
cd backend
uv pip install fastapi "uvicorn[standard]" psycopg2-binary pandas python-dotenv httpx pydantic claude-agent-sdk
```

或使用 pip:
```bash
cd backend
pip install fastapi "uvicorn[standard]" psycopg2-binary pandas python-dotenv httpx pydantic claude-agent-sdk
```

### 2. 启动服务

```bash
cd backend
python main.py
```

或使用 uvicorn:
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 注意事项

1. **本地 Claude 要求**: 需要确保本地安装了 Claude (node 软件) 并且可以正常使用
2. **响应时间**: 由于需要调用 Claude 进行分析，响应时间可能比原来的关键词匹配稍长
3. **错误处理**: 如果 Claude 响应解析失败，接口会返回默认的统计卡片
4. **日志记录**: 所有请求和 Claude 响应都会记录在日志中，便于调试

## 前端集成

前端需要修改原来调用 `/api/data-card` 的地方，改为调用 `/api/smart-data-card`。接口的请求和响应格式完全相同，只是接口路径变化。

**修改前**:
```javascript
const response = await fetch('/api/data-card', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: userQuery })
});
```

**修改后**:
```javascript
const response = await fetch('/api/smart-data-card', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: userQuery })
});
```

## 优势

✅ **智能理解**: 能理解复杂的自然语言查询  
✅ **上下文感知**: Claude 能更好地理解用户意图  
✅ **灵活扩展**: 添加新的卡片类型只需更新 prompt  
✅ **本地运行**: 使用本地 Claude，无需外部 API key  
✅ **更好的用户体验**: 用户可以用自然语言描述需求

## 故障排查

### 问题: Claude Agent SDK 导入错误

**解决方案**:
```bash
pip install claude-agent-sdk
# 或
uv pip install claude-agent-sdk
```

### 问题: 响应返回默认卡片

**可能原因**:
1. Claude 响应格式不正确
2. 本地 Claude 未正确配置

**检查方法**:
查看日志输出，确认 Claude 的实际响应内容

### 问题: 请求超时

**解决方案**:
增加超时设置或检查本地 Claude 是否正常运行

## 总结

通过引入 Claude Agent SDK，本项目的数据卡片推荐功能得到了显著提升。用户现在可以使用自然语言描述他们想要看到的数据，系统会智能地推荐最合适的数据卡片组合。

