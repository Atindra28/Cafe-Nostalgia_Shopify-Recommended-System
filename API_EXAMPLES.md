# API Examples and Sample Requests

This document provides comprehensive examples of API requests and responses for the Shopify AI Analytics application.

## Base URLs

- **API Gateway**: `http://localhost:3000`
- **AI Service**: `http://localhost:8000` (internal, not directly accessed by users)

## Authentication Endpoints

### 1. Initiate Shopify OAuth

**Request:**
```http
GET /api/v1/auth/shopify?shop=your-store.myshopify.com
```

**Response:** Redirects to Shopify OAuth page

---

### 2. Manual Store Credentials (Testing)

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/auth/manual \
  -H "Content-Type: application/json" \
  -d '{
    "shop": "test-store.myshopify.com",
    "access_token": "shpat_test_token_123456"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "Store credentials saved successfully",
  "shop": "test-store.myshopify.com"
}
```

---

### 3. List Authenticated Stores

**Request:**
```bash
curl http://localhost:3000/api/v1/auth/stores
```

**Response:**
```json
{
  "count": 2,
  "stores": [
    {
      "shop_name": "test-store.myshopify.com",
      "scope": "read_products,read_orders",
      "authenticated_at": "2025-12-25T10:30:00.000Z"
    },
    {
      "shop_name": "my-shop.myshopify.com",
      "scope": "read_products,read_orders,read_customers",
      "authenticated_at": "2025-12-24T15:20:00.000Z"
    }
  ]
}
```

## Question Endpoints

### 1. Top Selling Products

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "What were my top 5 selling products last week?"
  }'
```

**Response:**
```json
{
  "answer": "Your top 5 selling products last week were: 1. Blue Cotton T-Shirt (45 units sold), 2. Running Shoes Pro (32 units), 3. Ceramic Coffee Mug (28 units), 4. Leather Laptop Bag (22 units), and 5. Silicone Phone Case (19 units). These products accounted for 146 total units sold, representing strong performance in your apparel and accessories categories.",
  "confidence": "high",
  "metadata": {
    "query_used": "Shopify Admin API - Orders with product aggregation",
    "data_source": "orders",
    "response_time_ms": 3421
  }
}
```

---

### 2. Inventory Projection

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "How many units of Blue T-Shirt will I need next month?"
  }'
```

**Response:**
```json
{
  "answer": "Based on your sales data from the last 30 days, Blue T-Shirt sells an average of 12 units per week. For next month (4 weeks), you should plan for approximately 48-55 units to maintain adequate stock levels. I recommend ordering at least 60 units to account for potential demand spikes and avoid stockouts.",
  "confidence": "medium",
  "metadata": {
    "query_used": "Shopify Admin API - Orders filtered by product",
    "data_source": "orders",
    "response_time_ms": 2890
  }
}
```

---

### 3. Stock Alert

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "Which products are likely to go out of stock in 7 days?"
  }'
```

**Response:**
```json
{
  "answer": "Based on current inventory levels and recent sales velocity, 3 products are at risk of stockout within 7 days: 1. Running Shoes Pro (8 units remaining, selling 2/day - will run out in 4 days), 2. Wireless Earbuds (12 units, selling 1.5/day - 8 days), and 3. Yoga Mat Premium (15 units, selling 2/day - 7.5 days). I recommend prioritizing reorders for Running Shoes Pro immediately.",
  "confidence": "medium",
  "metadata": {
    "query_used": "Shopify Admin API - Inventory + Orders analysis",
    "data_source": "inventory",
    "response_time_ms": 4102
  }
}
```

---

### 4. Reorder Recommendations

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "How much inventory should I reorder based on last 30 days sales?"
  }'
```

**Response:**
```json
{
  "answer": "Based on the last 30 days of sales data, here are my reorder recommendations: Blue T-Shirt (48 units - your best seller), Running Shoes (35 units), Coffee Mug (30 units), Phone Case (25 units), and Laptop Bag (20 units). These quantities represent approximately 1 month of inventory based on current sales velocity, which will help you maintain healthy stock levels without over-investing in inventory.",
  "confidence": "high",
  "metadata": {
    "query_used": "Shopify Admin API - Orders aggregated by product",
    "data_source": "orders",
    "response_time_ms": 3654
  }
}
```

---

### 5. Repeat Customers

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "Which customers placed repeat orders in the last 90 days?"
  }'
```

**Response:**
```json
{
  "answer": "In the last 90 days, you had 23 repeat customers. Your top repeat customers are: Sarah Johnson (5 orders, $487 total), Michael Chen (4 orders, $356), and Emma Davis (4 orders, $298). These loyal customers represent 18% of your total revenue during this period. Consider creating a loyalty program or offering exclusive discounts to encourage continued purchases.",
  "confidence": "high",
  "metadata": {
    "query_used": "Shopify Admin API - Customers with order history",
    "data_source": "customers",
    "response_time_ms": 3201
  }
}
```

---

### 6. Revenue Analysis

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "What was my total revenue in the last 30 days?"
  }'
```

**Response:**
```json
{
  "answer": "Your total revenue for the last 30 days was $12,458.50 across 187 orders. This represents an average order value of $66.62. Compared to typical e-commerce benchmarks, your store is performing well with a healthy conversion rate. Your revenue is trending upward with week-over-week growth of approximately 8%.",
  "confidence": "high",
  "metadata": {
    "query_used": "Shopify Admin API - Orders with revenue aggregation",
    "data_source": "orders",
    "response_time_ms": 2567
  }
}
```

---

### 7. View Question History

**Request:**
```bash
curl http://localhost:3000/api/v1/questions/history/test-store.myshopify.com?limit=5
```

**Response:**
```json
{
  "store_id": "test-store.myshopify.com",
  "count": 5,
  "history": [
    {
      "question": "What was my total revenue in the last 30 days?",
      "answer": "Your total revenue for the last 30 days was $12,458.50...",
      "confidence": "high",
      "timestamp": "2025-12-25T11:45:30.000Z"
    },
    {
      "question": "Which customers placed repeat orders in the last 90 days?",
      "answer": "In the last 90 days, you had 23 repeat customers...",
      "confidence": "high",
      "timestamp": "2025-12-25T11:30:15.000Z"
    }
  ]
}
```

## Error Responses

### 1. Store Not Found

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "nonexistent-store.myshopify.com",
    "question": "What are my sales?"
  }'
```

**Response:** `404 Not Found`
```json
{
  "error": {
    "message": "Store 'nonexistent-store.myshopify.com' not found. Please authenticate first using /api/v1/auth/shopify",
    "status": 404
  }
}
```

---

### 2. Validation Error

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "Hi"
  }'
```

**Response:** `400 Bad Request`
```json
{
  "error": {
    "message": "Validation failed",
    "details": [
      {
        "msg": "question must be at least 5 characters",
        "param": "question",
        "location": "body"
      }
    ]
  }
}
```

---

### 3. AI Service Unavailable

**Response:** `503 Service Unavailable`
```json
{
  "error": {
    "message": "AI service is currently unavailable. Please try again later.",
    "status": 503
  }
}
```

---

### 4. Ambiguous Question

**Request:**
```bash
curl -X POST http://localhost:3000/api/v1/questions \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "test-store.myshopify.com",
    "question": "Tell me about my store"
  }'
```

**Response:** `200 OK` (but with low confidence)
```json
{
  "answer": "I'd be happy to help you understand your store better! However, your question is quite broad. Could you be more specific? For example, you could ask: 'What were my top selling products last week?', 'How many orders did I receive this month?', or 'Which products are running low on inventory?'. This will help me provide you with more accurate and actionable insights.",
  "confidence": "low",
  "metadata": {
    "query_used": "N/A - Question too ambiguous",
    "data_source": "none",
    "response_time_ms": 1234
  }
}
```

## Health Check Endpoints

### API Gateway Health

**Request:**
```bash
curl http://localhost:3000/health
```

**Response:**
```json
{
  "status": "ok",
  "service": "Shopify Analytics API",
  "timestamp": "2025-12-25T11:50:00.000Z"
}
```

### AI Service Health

**Request:**
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-25T11:50:00.000Z",
  "llm_provider": "gemini"
}
```

## PowerShell Examples (Windows)

For Windows users using PowerShell, use these formats:

```powershell
# Ask a question
$body = @{
    store_id = "test-store.myshopify.com"
    question = "What were my top 5 selling products last week?"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:3000/api/v1/questions" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body

# Add manual credentials
$creds = @{
    shop = "test-store.myshopify.com"
    access_token = "test_token_123"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:3000/api/v1/auth/manual" `
  -Method Post `
  -ContentType "application/json" `
  -Body $creds
```

## Testing Workflow

1. **Start both services** (API gateway + AI service)
2. **Add test credentials** using `/api/v1/auth/manual`
3. **Ask questions** using `/api/v1/questions`
4. **Check history** using `/api/v1/questions/history/:store_id`
5. **Monitor logs** in both terminal windows

---

**Note**: For production use with real Shopify stores, complete the OAuth flow instead of using manual credentials.
