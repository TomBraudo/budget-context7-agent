from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from agents.budget_context7 import find_library_recommendations
from utils.logger import get_logger
import json

# Get logger for API
logger = get_logger("api")

# Initialize FastAPI app
app = FastAPI(
    title="Budget Context7 Agent API",
    description="Library recommendation agent that uses Research Agent for finding the best libraries",
    version="1.0.0"
)

# Request/Response models
class LibraryQuery(BaseModel):
    query: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "I need to build a REST API with user authentication"
            }
        }

class LibraryResponse(BaseModel):
    status: str
    type: str = "library_recommendation"
    data: dict = {}
    metadata: dict = {}
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "type": "library_recommendation",
                "metadata": {
                    "language": "Python",
                    "use_case": "REST API with user authentication"
                },
                "data": {
                    "results": [
                        {
                            "rank": 1,
                            "title": "Example Title",
                            "url": "https://example.com",
                            "summary": "Example summary"
                        }
                    ]
                }
            }
        }

@app.get("/")
async def root():
    """Service info endpoint"""
    return {
        "service": "Budget Context7 Agent API",
        "status": "running",
        "version": "1.0.0",
        "description": "Library recommendation agent using Research Agent"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {"status": "healthy"}

@app.post("/recommend")
async def recommend_library(query: LibraryQuery):
    """
    Get help with programming questions (syntax or library recommendations).
    
    This endpoint intelligently routes between two paths:
    
    PATH 1 - Basic Syntax Questions (Fast):
    - Detects syntax questions (loops, conditions, string operations, etc.)
    - Returns formatted syntax help directly (no external API calls)
    - Response type: "syntax_help"
    
    PATH 2 - Library Recommendations (Uses Research Agent):
    - Refines the user's query to extract use case and language
    - Calls the Research Agent with an optimized search query
    - Returns library recommendations from web search
    - Response type: "library_recommendation"
    
    Args:
        query: LibraryQuery object containing the user's question
        
    Returns:
        JSON response with either syntax help or library recommendations
    """
    try:
        logger.info(f"API request received for query: '{query.query}'")
        
        if not query.query.strip():
            logger.warning("Empty query received")
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Call the Budget Context7 agent
        result_json_str = find_library_recommendations(query.query)
        
        # Parse the JSON string to validate it
        try:
            result_data = json.loads(result_json_str)
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON returned from agent: {e}")
            raise HTTPException(
                status_code=500, 
                detail="Failed to parse agent results"
            )
        
        # Check if it's an error response
        if result_data.get("status") == "error":
            logger.error(f"Agent returned error: {result_data.get('message')}")
            raise HTTPException(
                status_code=500,
                detail=result_data.get("message", "Agent returned an error")
            )
        
        logger.info("API request completed successfully")
        
        # Return the response with type field
        response_type = result_data.get("type", "library_recommendation")
        
        return {
            "status": result_data.get("status", "success"),
            "type": response_type,
            "data": result_data.get("data", {}),
            "metadata": result_data.get("metadata", {})
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"API error: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)

