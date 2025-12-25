# Shopify AI Analytics - Architecture Documentation

## System Overview

The Shopify AI Analytics application is designed as a microservices architecture with clear separation of concerns between the API gateway and the AI processing service.

## High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        User[User/Client]
    end
    
    subgraph "API Gateway Layer"
        API[Node.js Express API<br/>Port 3000]
        DB[(SQLite Database<br/>Encrypted Credentials)]
    end
    
    subgraph "AI Service Layer"
        AI[Python FastAPI Service<br/>Port 8000]
        Agent[Question Agent<br/>Agentic Workflow]
        LLM[LLM Service<br/>Gemini/OpenAI]
    end
    
    subgraph "External Services"
        Shopify[Shopify Admin API<br/>OAuth + Data]
    end
    
    User -->|HTTP Request| API
    API -->|Store/Retrieve| DB
    API -->|Forward Question| AI
    AI -->|Process| Agent
    Agent -->|Generate| LLM
    Agent -->|Fetch Data| Shopify
    API -->|OAuth Flow| Shopify
    AI -->|Response| API
    API -->|JSON Response| User
```

## Component Details

### 1. Node.js API Gateway

**Responsibilities:**
- Accept and validate incoming requests
- Handle Shopify OAuth authentication
- Store and manage access tokens securely
- Route questions to AI service
- Log question history
- Format and return responses

**Technology Stack:**
- Express.js (web framework)
- SQLite (database)
- Crypto-JS (encryption)
- Axios (HTTP client)

**Key Files:**
- `src/server.js` - Main application entry point
- `src/routes/auth.js` - OAuth endpoints
- `src/routes/questions.js` - Question processing
- `src/models/Store.js` - Store credential management
- `src/services/AIServiceClient.js` - AI service communication

### 2. Python AI Service

**Responsibilities:**
- Process natural language questions
- Implement agentic reasoning workflow
- Generate Shopify query strategies
- Fetch and analyze data
- Convert results to business insights

**Technology Stack:**
- FastAPI (web framework)
- Google Gemini / OpenAI (LLM)
- HTTPX (async HTTP client)
- Pydantic (data validation)

**Key Files:**
- `app/main.py` - FastAPI application
- `app/agents/question_agent.py` - Core agentic workflow
- `app/services/llm_service.py` - LLM integration
- `app/services/shopify_client.py` - Shopify API client
- `app/utils/prompts.py` - LLM prompt templates

## Data Flow

### Question Processing Flow

```mermaid
sequenceDiagram
    participant U as User
    participant API as API Gateway
    participant DB as Database
    participant AI as AI Service
    participant LLM as LLM (Gemini)
    participant S as Shopify API
    
    U->>API: POST /api/v1/questions
    API->>API: Validate request
    API->>DB: Get store credentials
    DB-->>API: Access token
    API->>AI: Forward question + token
    
    AI->>LLM: Classify intent
    LLM-->>AI: Intent + entities
    
    AI->>LLM: Generate query plan
    LLM-->>AI: Data fetch strategy
    
    AI->>S: Fetch Shopify data
    S-->>AI: Raw data (orders/products)
    
    AI->>AI: Analyze & aggregate
    
    AI->>LLM: Explain results
    LLM-->>AI: Business insights
    
    AI-->>API: Formatted answer
    API->>DB: Log question
    API-->>U: JSON response
```

### OAuth Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant API as API Gateway
    participant S as Shopify
    participant DB as Database
    
    U->>API: GET /auth/shopify?shop=store.myshopify.com
    API->>S: Redirect to OAuth page
    U->>S: Approve permissions
    S->>API: Callback with auth code
    API->>S: Exchange code for token
    S-->>API: Access token + scopes
    API->>DB: Store encrypted token
    API-->>U: Success response
```

## Agentic Workflow Deep Dive

The AI service implements a sophisticated multi-step reasoning process:

### Workflow Stages

```mermaid
graph LR
    A[1. Intent<br/>Understanding] --> B[2. Planning]
    B --> C[3. Query<br/>Generation]
    C --> D[4. Execution]
    D --> E[5. Analysis]
    E --> F[6. Explanation]
    
    style A fill:#e1f5ff
    style B fill:#fff4e1
    style C fill:#ffe1f5
    style D fill:#e1ffe1
    style E fill:#f5e1ff
    style F fill:#ffe1e1
```

#### Stage 1: Intent Understanding
**Input:** Natural language question  
**Process:** LLM classifies into categories (inventory, sales, customers, forecasting)  
**Output:** Intent type, confidence, time period, entities

**Example:**
```
Question: "What were my top 5 selling products last week?"
→ Intent: sales
→ Confidence: high
→ Time period: last_7_days
→ Entities: {metric: "units", limit: 5}
```

#### Stage 2: Planning
**Input:** Intent classification  
**Process:** Determine required data sources and methods  
**Output:** Data source selection (orders, products, customers, inventory)

#### Stage 3: Query Generation
**Input:** Intent + Plan  
**Process:** LLM generates Shopify API strategy  
**Output:** API method, parameters, filters, aggregation plan

**Example:**
```json
{
  "data_source": "orders",
  "method": "get_orders_in_date_range",
  "parameters": {"days_back": 7},
  "aggregation": {
    "type": "top_n",
    "group_by": "product",
    "limit": 5
  }
}
```

#### Stage 4: Execution
**Input:** Query plan  
**Process:** Call Shopify Admin API  
**Output:** Raw JSON data

#### Stage 5: Analysis
**Input:** Raw data + aggregation plan  
**Process:** Aggregate, filter, sort data  
**Output:** Processed metrics and statistics

**Aggregation Types:**
- `top_n`: Top N items by metric
- `sum`: Total sum of field
- `count`: Count of records
- `average`: Average value

#### Stage 6: Explanation
**Input:** Analysis results + original question  
**Process:** LLM converts technical data to business language  
**Output:** Human-friendly answer with insights

## Security Architecture

### Data Protection

```mermaid
graph TB
    subgraph "API Gateway Security"
        A[Input Validation] --> B[Request Sanitization]
        B --> C[Token Encryption]
        C --> D[Secure Storage]
    end
    
    subgraph "Communication Security"
        E[HTTPS in Production]
        F[API Key Protection]
        G[Environment Variables]
    end
    
    subgraph "Access Control"
        H[OAuth 2.0]
        I[Scoped Permissions]
        J[Token Rotation]
    end
```

**Security Measures:**
1. **Encrypted Storage**: Access tokens encrypted with AES-256
2. **Environment Variables**: Sensitive data never hardcoded
3. **Input Validation**: All inputs validated before processing
4. **OAuth 2.0**: Industry-standard authentication
5. **Scoped Permissions**: Minimal required Shopify scopes
6. **HTTPS**: Required for production deployment

## Database Schema

### Stores Table
```sql
CREATE TABLE stores (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  shop_name TEXT UNIQUE NOT NULL,
  access_token TEXT NOT NULL,  -- Encrypted
  scope TEXT,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

### Question Logs Table
```sql
CREATE TABLE question_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  shop_name TEXT NOT NULL,
  question TEXT NOT NULL,
  answer TEXT,
  confidence TEXT,
  query_used TEXT,
  data_source TEXT,
  response_time_ms INTEGER,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (shop_name) REFERENCES stores(shop_name)
);
```

## Scalability Considerations

### Current Architecture
- **Single instance** of each service
- **SQLite** for simplicity
- **Synchronous** request processing

### Production Scaling

**Horizontal Scaling:**
- Deploy multiple API gateway instances behind load balancer
- Deploy multiple AI service instances
- Use message queue (Redis/RabbitMQ) for async processing

**Database:**
- Migrate to PostgreSQL for production
- Implement connection pooling
- Add read replicas for query history

**Caching:**
- Cache Shopify responses (5-minute TTL)
- Cache LLM responses for identical questions
- Use Redis for distributed caching

**Performance Optimization:**
- Implement request queuing
- Add rate limiting per store
- Batch similar questions
- Optimize LLM prompts for faster responses

## Error Handling Strategy

```mermaid
graph TD
    A[Request Received] --> B{Valid Input?}
    B -->|No| C[400 Bad Request]
    B -->|Yes| D{Store Exists?}
    D -->|No| E[404 Not Found]
    D -->|Yes| F{AI Service Available?}
    F -->|No| G[503 Service Unavailable]
    F -->|Yes| H{Shopify API Success?}
    H -->|No| I[502 Bad Gateway]
    H -->|Yes| J{LLM Success?}
    J -->|No| K[Fallback Response]
    J -->|Yes| L[200 Success]
```

**Error Categories:**
1. **Client Errors (4xx)**: Invalid input, missing store
2. **Service Errors (5xx)**: AI service down, Shopify API failure
3. **Graceful Degradation**: Fallback responses when LLM fails
4. **Retry Logic**: Automatic retries for transient failures

## Monitoring & Observability

**Recommended Metrics:**
- Request latency (p50, p95, p99)
- Error rates by type
- LLM API usage and costs
- Shopify API rate limit usage
- Question confidence distribution
- Popular question patterns

**Logging:**
- Structured JSON logs
- Request/response logging
- Error stack traces
- Performance metrics

## Future Enhancements

1. **Conversation Memory**: Multi-turn conversations with context
2. **Query Validation**: Validate ShopifyQL before execution
3. **Advanced Analytics**: Trend detection, anomaly alerts
4. **Multi-Store Support**: Compare metrics across stores
5. **Webhook Integration**: Real-time data updates
6. **Custom Dashboards**: Visual analytics interface
7. **A/B Testing**: Compare LLM providers and prompts

---

**Architecture Version**: 1.0  
**Last Updated**: December 2025
