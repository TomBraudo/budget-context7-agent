from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from utils.config import (
    HUGGINGFACE_API_KEY, 
    HUGGINGFACE_API_BASE, 
    LLAMA_MODEL_NAME, 
    DEFAULT_TEMPERATURE, 
    DEFAULT_MAX_TOKENS
)
from utils.logger import get_logger
import json

# Get logger for this module
logger = get_logger("chains.refine_query")

# Instantiate LLM with Llama 3.3 70B via HuggingFace
llm = ChatOpenAI(
    model=LLAMA_MODEL_NAME,
    temperature=DEFAULT_TEMPERATURE,
    max_tokens=DEFAULT_MAX_TOKENS,
    base_url=HUGGINGFACE_API_BASE,
    api_key=HUGGINGFACE_API_KEY
)

# Create a prompt template for query refinement
refine_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a helpful assistant that analyzes user queries about finding libraries or tools.

Your task:
1. Extract the programming language (default to "Python" if not mentioned)
2. Identify the use case or problem they want to solve
3. Create an optimized search query for finding library recommendations

Return ONLY valid JSON (no markdown, no extra text) in this structure:
{{
  "language": "...",
  "use_case": "...",
  "search_query": "..."
}}

The search_query should be formatted like "best [language] libraries for [use case]"

Examples:
- Input: "I need to build a web scraper"
  Output: {{"language": "Python", "use_case": "web scraping", "search_query": "best Python libraries for web scraping"}}

- Input: "what JavaScript framework should I use for a real-time dashboard"
  Output: {{"language": "JavaScript", "use_case": "real-time dashboard", "search_query": "best JavaScript frameworks for real-time dashboards"}}

Return ONLY the JSON object, nothing else."""),
    ("user", "Analyze this query and extract the information:\n\n{query}")
])

# Create the chain
refine_chain = refine_prompt | llm


def refine_user_query(user_query: str) -> dict:
    """
    Refines a user query to extract language, use case, and generate search query.
    
    Args:
        user_query: The raw user question
        
    Returns:
        dict: Contains 'language', 'use_case', and 'search_query'
    """
    logger.info(f"🔍 Refining query: '{user_query}'")
    
    try:
        # Invoke the chain
        response = refine_chain.invoke({"query": user_query})
        
        # Parse the JSON response
        refined_data = json.loads(response.content)
        
        logger.info(f"✅ Query refined successfully: {refined_data}")
        return refined_data
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse LLM response as JSON: {e}")
        logger.error(f"Response content: {response.content}")
        
        # Fallback: create a basic refined query
        return {
            "language": "Python",
            "use_case": user_query,
            "search_query": f"best Python libraries for {user_query}"
        }
    
    except Exception as e:
        logger.error(f"❌ Error refining query: {e}", exc_info=True)
        
        # Fallback
        return {
            "language": "Python",
            "use_case": user_query,
            "search_query": f"best libraries for {user_query}"
        }

