# Twitter Data Analysis Platform - Frontend & Backend

## Project Structure

```
twitter/
├── backend/               # FastAPI backend
│   ├── main.py           # Main API application
│   ├── pyproject.toml    # Python dependencies (uv)
│   └── .env              # Environment variables
├── frontend/              # Vue 3 frontend
│   ├── src/
│   │   ├── components/   # Vue components
│   │   ├── api/          # API client
│   │   ├── App.vue       # Main app component
│   │   ├── main.js       # Entry point
│   │   └── style.css     # Global styles
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
└── pic/                   # Analysis images
```

## Setup Instructions

### Backend Setup

1. Install uv (if not already installed):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. Navigate to backend directory:
```bash
cd backend
```

3. Install dependencies using uv:
```bash
uv pip install -e .
```

4. Copy .env.example to .env and configure:
```bash
cp .env.example .env
```

5. Run the backend server:
```bash
python main.py
# Or with uvicorn directly:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

Frontend will be available at: `http://localhost:5173`

## Features

### Backend API Endpoints

- `GET /api/stats` - Get overall statistics
- `GET /api/clusters` - Get cluster information
- `GET /api/topics` - Get LDA topic information
- `GET /api/wordcloud/{sentiment_type}` - Get word cloud data
- `GET /api/sentiment/distribution` - Get sentiment distribution for pie chart
- `GET /api/topics/distribution` - Get top topics for bar chart
- `POST /api/chat` - AI chat endpoint
- `POST /api/data-card` - Determine which data cards to show

### Frontend Features

- **AI Chat Interface**: Conversational interface powered by Claude AI
- **Data Visualizations**:
  - Overview statistics cards
  - Cluster analysis cards
  - Topic modeling cards
  - Word clouds (overall, positive, negative, neutral)
  - Sentiment distribution pie chart
  - Topics distribution bar chart
- **Responsive Design**: Dark theme with modern UI
- **Real-time Data**: Dynamic loading from backend API

## Technologies Used

### Backend
- FastAPI - Modern Python web framework
- PostgreSQL - Database for tweet data
- Pandas - Data manipulation
- psycopg2 - PostgreSQL adapter
- httpx - Async HTTP client for OpenRouter API
- uv - Fast Python package installer

### Frontend
- Vue 3 - Progressive JavaScript framework
- Vite - Fast build tool
- Chart.js - Charts and graphs
- Axios - HTTP client
- Canvas API - Word cloud rendering

## Environment Variables

### Backend (.env)
```
DATABASE_HOST=localhost
DATABASE_NAME=twitter_db

OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_MODEL=anthropic/claude-3.5-haiku
```

## Development

### Backend Development
```bash
cd backend
python main.py
```

### Frontend Development
```bash
cd frontend
npm run dev
```

### Building for Production

Frontend:
```bash
cd frontend
npm run build
```

The built files will be in `frontend/dist/`

## API Documentation

Once the backend is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Notes

- Ensure PostgreSQL database is running with the twitter_db database
- Make sure the API key for OpenRouter is configured in backend/.env
- Frontend proxies API requests to backend during development
- For production, configure proper CORS settings and API URLs

