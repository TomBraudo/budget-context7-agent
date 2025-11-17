import requests
from utils.config import RESEARCH_AGENT_URL
from utils.logger import get_logger
import json

# Get logger for this module
logger = get_logger("tools.research_client")


def call_research_agent(query: str, timeout: int = 60) -> str:
    """
    Call the Research Agent API to get library recommendations.
    
    Args:
        query: The refined search query
        timeout: Request timeout in seconds
        
    Returns:
        str: JSON string with research results, or error JSON if failed
    """
    logger.info(f"📞 Calling Research Agent with query: '{query}'")
    
    try:
        response = requests.post(
            f"{RESEARCH_AGENT_URL}/research",
            json={"query": query},
            timeout=timeout
        )
        
        response.raise_for_status()
        
        # Get the full response
        result = response.json()
        
        logger.info(f"✅ Research Agent responded successfully")
        logger.debug(f"Response: {json.dumps(result, indent=2)[:200]}...")
        
        # Return as JSON string for consistency
        return json.dumps(result)
        
    except requests.exceptions.Timeout:
        logger.error("❌ Research Agent request timed out")
        return json.dumps({
            "status": "error",
            "message": "Research Agent request timed out"
        })
        
    except requests.exceptions.ConnectionError:
        logger.error(f"❌ Could not connect to Research Agent at {RESEARCH_AGENT_URL}")
        return json.dumps({
            "status": "error",
            "message": f"Could not connect to Research Agent. Is it running at {RESEARCH_AGENT_URL}?"
        })
        
    except Exception as e:
        logger.error(f"❌ Error calling Research Agent: {e}", exc_info=True)
        return json.dumps({
            "status": "error",
            "message": f"Error calling Research Agent: {str(e)}"
        })

