# Shopify AI Analytics Application

A mini AI-powered analytics application that connects to Shopify stores, translates natural language questions into data queries, and returns business-friendly insights.

## 🎯 Overview

This application demonstrates:
- **System Design**: Clean separation between API gateway and AI service
- **API Architecture**: RESTful Node.js/Express API with proper error handling
- **AI/LLM Integration**: Google Gemini (or OpenAI) for intelligent question processing
- **Agentic Workflow**: Multi-step reasoning process for data analysis
- **Shopify Integration**: OAuth authentication and Admin API usage

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────────┐         ┌─────────────┐
│             │         │                  │         │             │
│   User      │────────▶│  Node.js API     │────────▶│  Python AI  │
│             │         │  Gateway         │         │  Service    │
│             │◀────────│  (Port 3000)     │◀────────│  (Port 8000)│
│             │         │                  │         │             │
└─────────────┘         └──────────────────┘         └─────────────┘
                               │                            │
                               │                            │
                               ▼                            ▼
                        ┌─────────────┐            ┌──────────────┐
                        │   SQLite    │            │   Shopify    │
                        │   Database  │            │   Admin API  │
                        └─────────────┘            └──────────────┘
```

### Components

1. **Node.js API Gateway** (`shopify-analytics-api/`)
   - Handles Shopify OAuth authentication
   - Validates and routes requests
   - Stores credentials securely (encrypted)
   - Logs question history

2. **Python AI Service** (`ai-service/`)
   - Processes natural language questions
   - Implements agentic workflow
   - Generates data fetching strategies
   - Converts technical data to business insights

## 🚀 Quick Start

### Prerequisites

- **Node.js** 18+ (for API gateway)
- **Python** 3.10+ (for AI service)
- **Shopify Partner Account** (for OAuth - optional for testing)
- **Google Gemini API Key** or **OpenAI API Key**

### Installation

#### 1. Clone/Download the Project

```bash
cd "c:\Users\HP\Desktop\cafe nostalgia intershala"
```

#### 2. Set Up Node.js API Gateway

```bash
cd shopify-analytics-api

# Install dependencies
npm install

# Create environment file
copy .env.example .env

# Edit .env and add your configuration:
# - SHOPIFY_API_KEY (from Shopify Partner Dashboard)
# - SHOPIFY_API_SECRET (from Shopify Partner Dashboard)
# - ENCRYPTION_KEY (generate a random 32-character string)
```

#### 3. Set Up Python AI Service

```bash
cd ..\ai-service

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create environment file
copy .env.example .env

# Edit .env and add your API key:
# - GEMINI_API_KEY (from Google AI Studio)
# OR
# - OPENAI_API_KEY (from OpenAI Platform)
```

### Getting API Keys

#### Google Gemini API Key (Recommended - Free Tier Available)

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the key to `.env` as `GEMINI_API_KEY`

#### OpenAI API Key (Alternative)

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Create a new API key
3. Copy the key to `.env` as `OPENAI_API_KEY`
4. Set `LLM_PROVIDER=openai` in `.env`

### Running the Application

#### Terminal 1: Start Python AI Service

```bash
cd ai-service
venv\Scripts\activate
python -m uvicorn app.main:app --reload --port 8000
```

You should see:
```
✅ Initialized Gemini LLM (gemini-pro)
🤖 Question Agent initialized
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Terminal 2: Start Node.js API Gateway

```bash
cd shopify-analytics-api
npm run dev
```

You should see:
```
📦 Connected to SQLite database
✅ Database tables initialized
🚀 Shopify Analytics API Server running on port 3000
```

### Testing Without Shopify Store (Quick Test)

For quick testing without setting up Shopify OAuth:

```bash
# Add mock store credentials
curl -X POST http://localhost:3000/api/v1/auth/manual ^
  -H "Content-Type: application/json" ^
  -d "{\"shop\": \"test-store.myshopify.com\", \"access_token\": \"test_token_123\"}"

# Ask a question (will use mock/demo mode)
curl -X POST http://localhost:3000/api/v1/questions ^
  -H "Content-Type: application/json" ^
  -d "{\"store_id\": \"test-store.myshopify.com\", \"question\": \"What were my top 5 selling products last week?\"}"
```

## 📖 Usage Guide

### 1. Authenticate with Shopify (Production Setup)

#### Create a Shopify App

1. Go to [Shopify Partners](https://partners.shopify.com/)
2. Create a new app
3. Set OAuth redirect URL: `http://localhost:3000/api/v1/auth/callback`
4. Request scopes: `read_products`, `read_orders`, `read_customers`, `read_inventory`
5. Copy API Key and Secret to `.env`

#### Initiate OAuth Flow

```bash
# Open in browser:
http://localhost:3000/api/v1/auth/shopify?shop=your-store.myshopify.com
```

Follow the OAuth flow, and credentials will be stored securely.

### 2. Ask Questions

```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "your-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

**Response:**
```json
{
  "answer": "Your top 5 selling products last week were: 1. Blue T-Shirt (45 units), 2. Running Shoes (32 units), 3. Coffee Mug (28 units), 4. Laptop Bag (22 units), 5. Phone Case (19 units). Total sales across these products: 146 units.",
  "confidence": "high",
  "metadata": {
    "query_used": "Shopify Admin API - Orders",
    "data_source": "orders",
    "response_time_ms": 3421
  }
}
```

### 3. Example Questions

**Inventory Questions:**
```bash
# Inventory projection
"How many units of Blue T-Shirt will I need next month?"

# Stock alerts
"Which products are likely to go out of stock in 7 days?"

# Reorder recommendations
"How much inventory should I reorder based on last 30 days sales?"
```

**Sales Questions:**
```bash
# Top products
"What were my top 5 selling products last week?"

# Sales trends
"How are my sales trending compared to last month?"

# Revenue analysis
"What was my total revenue in the last 30 days?"
```

**Customer Questions:**
```bash
# Repeat customers
"Which customers placed repeat orders in the last 90 days?"

# Customer behavior
"How many new customers did I get this month?"
```

### 4. View Question History

```bash
curl http://localhost:3000/api/v1/questions/history/your-store.myshopify.com?limit=10
```

## 🧠 Agentic Workflow Explained

The AI service implements a sophisticated multi-step reasoning process:

### Step 1: Intent Understanding
- Classifies question into categories (inventory, sales, customers, forecasting)
- Extracts entities (product names, time periods, metrics)
- Determines confidence level

### Step 2: Planning
- Decides which Shopify data sources are needed
- Determines appropriate API methods
- Plans data aggregation strategy

### Step 3: Query Generation
- Creates Shopify API call strategy
- Sets parameters (date ranges, limits, filters)
- Validates query correctness

### Step 4: Execution
- Fetches data from Shopify Admin API
- Handles errors and retries
- Validates data completeness

### Step 5: Analysis
- Aggregates data (sum, count, average, top N)
- Filters and sorts results
- Calculates metrics

### Step 6: Explanation
- Converts technical data to business language
- Provides actionable insights
- Includes confidence scores

## 📁 Project Structure

```
cafe nostalgia intershala/
├── shopify-analytics-api/          # Node.js API Gateway
│   ├── src/
│   │   ├── server.js               # Express app entry point
│   │   ├── database/
│   │   │   └── db.js               # SQLite database setup
│   │   ├── models/
│   │   │   ├── Store.js            # Store credentials model
│   │   │   └── QuestionLog.js      # Question history model
│   │   ├── routes/
│   │   │   ├── auth.js             # OAuth endpoints
│   │   │   └── questions.js        # Question processing endpoint
│   │   └── services/
│   │       └── AIServiceClient.js  # Python service HTTP client
│   ├── package.json
│   └── .env.example
│
├── ai-service/                      # Python AI Service
│   ├── app/
│   │   ├── main.py                 # FastAPI entry point
│   │   ├── agents/
│   │   │   └── question_agent.py   # Main agentic workflow
│   │   ├── services/
│   │   │   ├── llm_service.py      # LLM integration
│   │   │   └── shopify_client.py   # Shopify API client
│   │   └── utils/
│   │       └── prompts.py          # LLM prompts
│   ├── requirements.txt
│   └── .env.example
│
└── README.md                        # This file
```

## 🔒 Security Features

- **Encrypted Token Storage**: Shopify access tokens encrypted with AES
- **Environment Variables**: Sensitive data in `.env` files (not committed)
- **HTTPS Required**: Production should use HTTPS
- **Input Validation**: All inputs validated before processing
- **Rate Limiting**: Can be added via middleware

## 🧪 Testing

### Health Checks

```bash
# API Gateway health
curl http://localhost:3000/health

# AI Service health
curl http://localhost:8000/health
```

### Test Endpoints

```bash
# List authenticated stores
curl http://localhost:3000/api/v1/auth/stores

# View question history
curl http://localhost:3000/api/v1/questions/history/your-store.myshopify.com
```

## 🐛 Troubleshooting

### Python Service Won't Start

**Error:** `ModuleNotFoundError: No module named 'fastapi'`

**Solution:**
```bash
cd ai-service
venv\Scripts\activate
pip install -r requirements.txt
```

### LLM API Errors

**Error:** `GEMINI_API_KEY not set`

**Solution:** Make sure you've created `.env` from `.env.example` and added your API key.

### Node.js API Errors

**Error:** `AI service unavailable`

**Solution:** Make sure Python service is running on port 8000.

### Shopify OAuth Errors

**Error:** `Invalid redirect_uri`

**Solution:** In Shopify Partner Dashboard, set redirect URL to exactly: `http://localhost:3000/api/v1/auth/callback`

## 📊 Performance

- **Average Response Time**: 2-5 seconds (depends on LLM and Shopify API)
- **Concurrent Requests**: Supports multiple simultaneous questions
- **Caching**: Can be enabled for Shopify responses (5-minute TTL)

## 🚀 Deployment

### Production Checklist

- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS
- [ ] Set strong `ENCRYPTION_KEY`
- [ ] Add rate limiting
- [ ] Configure CORS properly
- [ ] Use production LLM API keys
- [ ] Set up monitoring/logging
- [ ] Configure Shopify app for production domain

## 📝 License

MIT License - Feel free to use for learning and projects

## 🤝 Contributing

This is a demonstration project. Feel free to fork and enhance!

## 📧 Support

For issues or questions, please check:
1. Environment variables are set correctly
2. Both services are running
3. API keys are valid
4. Shopify store is accessible

---

**Built with ❤️ for Shopify AI Analytics Assignment**
