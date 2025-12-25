from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv
import os
from datetime import datetime

from app.agents.question_agent import QuestionAgent

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Shopify AI Analytics Service",
    description="AI-powered natural language analytics for Shopify stores",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request/Response Models
class QuestionRequest(BaseModel):
    shop_name: str = Field(..., description="Shopify store name (e.g., store.myshopify.com)")
    access_token: str = Field(..., description="Shopify access token")
    question: str = Field(..., min_length=5, description="Natural language question")

class QuestionResponse(BaseModel):
    answer: str = Field(..., description="Business-friendly answer")
    confidence: str = Field(..., description="Confidence level: low, medium, high")
    query_used: str = Field(None, description="ShopifyQL or API query used")
    data_source: str = Field(None, description="Data source queried (orders, products, etc.)")
    reasoning: str = Field(None, description="Agent's reasoning process")

# Initialize the agent
agent = QuestionAgent()

@app.get("/")
async def root():
    """Root endpoint with service information"""
    return {
        "service": "Shopify AI Analytics Service",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "ask": "POST /api/v1/ask",
            "health": "GET /health"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "llm_provider": os.getenv("LLM_PROVIDER", "gemini")
    }

@app.post("/api/v1/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """
    Process a natural language question about Shopify data
    
    This endpoint:
    1. Analyzes the question to understand intent
    2. Generates appropriate ShopifyQL or API queries
    3. Fetches data from Shopify
    4. Converts results into business-friendly insights
    """
    try:
        print(f"\n{'='*60}")
        print(f"📥 New Question Received")
        print(f"   Shop: {request.shop_name}")
        print(f"   Question: {request.question}")
        print(f"{'='*60}\n")

        # Process question through the agent
        result = await agent.process_question(
            shop_name=request.shop_name,
            access_token=request.access_token,
            question=request.question
        )

        print(f"\n{'='*60}")
        print(f"✅ Question Processed Successfully")
        print(f"   Confidence: {result['confidence']}")
        print(f"   Data Source: {result['data_source']}")
        print(f"{'='*60}\n")

        return QuestionResponse(**result)

    except ValueError as e:
        # Handle validation errors
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        # Handle unexpected errors
        print(f"❌ Error processing question: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process question: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
