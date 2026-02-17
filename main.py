"""
FastAPI backend for AI-powered product discovery
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict
from services.ai_service import ProductDiscoveryAI
from services.edible_api import EdibleArrangementsAPI
import os

app = FastAPI(title="Edible Arrangements AI Product Discovery")

# Serve static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services (with error handling)
try:
    ai_service = ProductDiscoveryAI()
    edible_api = EdibleArrangementsAPI()
    services_available = True
except Exception as e:
    print(f"Warning: Services initialization failed: {e}")
    print("Please ensure OPENAI_API_KEY is set in .env file")
    ai_service = None
    edible_api = EdibleArrangementsAPI()  # This should still work
    services_available = False


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[ChatMessage]] = None


class SearchRequest(BaseModel):
    keyword: str


class CompareRequest(BaseModel):
    product_ids: List[str]
    search_results: Optional[List[Dict]] = None


@app.get("/")
def root():
    """Serve the main HTML page"""
    html_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(html_path):
        return FileResponse(html_path)
    return {"message": "Edible Arrangements AI Product Discovery API", "status": "running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    Main chat endpoint for product discovery conversation
    """
    if not services_available or ai_service is None:
        raise HTTPException(
            status_code=503, 
            detail="AI service is not available. Please ensure OPENAI_API_KEY is set in .env file"
        )
    
    try:
        # Convert conversation history if provided
        history = None
        if request.conversation_history:
            history = [{"role": msg.role, "content": msg.content} for msg in request.conversation_history]
        
        result = ai_service.chat(request.message, history)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")


@app.post("/api/search")
async def search(request: SearchRequest):
    """
    Direct product search endpoint
    """
    try:
        products = edible_api.get_products(request.keyword)
        return {
            "keyword": request.keyword,
            "products": products,
            "count": len(products)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error searching products: {str(e)}")


@app.post("/api/compare")
async def compare(request: CompareRequest):
    """
    Compare multiple products
    """
    if not services_available or ai_service is None:
        raise HTTPException(
            status_code=503, 
            detail="AI service is not available. Please ensure OPENAI_API_KEY is set in .env file"
        )
    
    try:
        # If search results not provided, we'd need to search first
        # For now, assume they're provided or search results are cached
        if not request.search_results:
            return {
                "error": "Search results required for comparison",
                "response": "Please search for products first, then compare them."
            }
        
        result = ai_service.compare_products(request.product_ids, request.search_results)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error comparing products: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

