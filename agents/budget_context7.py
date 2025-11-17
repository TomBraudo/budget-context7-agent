from langchain_openai import ChatOpenAI
from langchain_core.documents import Document
from utils.config import (
    HUGGINGFACE_API_KEY, 
    HUGGINGFACE_API_BASE, 
    LLAMA_MODEL_NAME, 
    DEFAULT_TEMPERATURE, 
    DEFAULT_MAX_TOKENS,
    validate_config
)
from tools.research_client import call_research_agent
from chains.refine_query import refine_user_query
from chains.syntax_helper import is_syntax_question, generate_syntax_help
from utils.logger import get_logger
import json

# Get logger for this module
logger = get_logger("agents.budget_context7")

# Validate configuration
validate_config()
logger.info("✅ Configuration validated successfully")

# Instantiate the Llama 3.3 70B LLM with HuggingFace API
llm = ChatOpenAI(
    model=LLAMA_MODEL_NAME,
    temperature=DEFAULT_TEMPERATURE,
    max_tokens=DEFAULT_MAX_TOKENS,
    base_url=HUGGINGFACE_API_BASE,
    api_key=HUGGINGFACE_API_KEY
)


def find_library_recommendations(user_query: str) -> str:
    """
    High-level function to help users with programming questions.
    
    This agent intelligently routes between two paths:
    
    PATH 1 - Basic Syntax Questions (Fast, no external API calls):
    1. Detects if query is about basic programming syntax
    2. Generates syntax help directly using LLM
    3. Returns formatted syntax examples
    
    PATH 2 - Library Recommendations (Uses Research Agent):
    1. Refines the user's request into a clear use case
    2. Extracts the programming language (defaults to Python if not specified)
    3. Calls the Research Agent with the refined query
    4. Returns JSON-formatted library recommendations
    
    Args:
        user_query: The user's question about syntax or which library to use
        
    Returns:
        str: JSON formatted string with either syntax help or library recommendations
    """
    logger.info("=" * 80)
    logger.info(f"🚀 Budget Context7 Agent started for query: '{user_query}'")
    logger.info("=" * 80)
    
    # Step 0: Determine if this is a syntax question or library recommendation
    logger.info("🤔 Analyzing query type (syntax vs library recommendation)...")
    detection_result = is_syntax_question(user_query)
    
    is_syntax = detection_result.get("is_syntax_question", False)
    language = detection_result.get("language", "Python")
    topic = detection_result.get("topic", "")
    
    # PATH 1: Handle basic syntax questions directly (fast path)
    if is_syntax:
        logger.info("⚡ Detected SYNTAX question - using fast path (no Research Agent)")
        logger.info(f"   Language: {language}, Topic: {topic}")
        
        syntax_result = generate_syntax_help(user_query, language, topic)
        
        logger.info("=" * 80)
        logger.info("🎉 Budget Context7 Agent completed (syntax help)!")
        logger.info("=" * 80)
        
        return syntax_result
    
    # PATH 2: Handle library recommendations (research path)
    logger.info("📚 Detected LIBRARY RECOMMENDATION question - using Research Agent")
    
    # Step 1: Refine the user query and extract use case + programming language
    logger.info("🔍 Refining user query to extract use case and language...")
    refined_data = refine_user_query(user_query)
    
    use_case = refined_data.get("use_case", "")
    language = refined_data.get("language", "Python")
    search_query = refined_data.get("search_query", "")
    
    logger.info(f"✅ Extracted - Use Case: '{use_case}', Language: '{language}'")
    logger.info(f"📝 Generated search query: '{search_query}'")
    
    # Step 2: Call the Research Agent with the refined query
    logger.info("🔎 Calling Research Agent API...")
    research_results = call_research_agent(search_query)
    
    if not research_results:
        logger.error("❌ Research Agent returned no results")
        return json.dumps({
            "status": "error",
            "type": "library_recommendation",
            "message": "Failed to get research results"
        })
    
    logger.info("✅ Research results received")
    
    # Add metadata to distinguish this as library recommendation
    try:
        result_data = json.loads(research_results)
        if result_data.get("status") == "success" and "type" not in result_data:
            result_data["type"] = "library_recommendation"
            research_results = json.dumps(result_data)
    except:
        pass  # If parsing fails, just return as-is
    
    logger.info("=" * 80)
    logger.info("🎉 Budget Context7 Agent completed (library recommendations)!")
    logger.info("=" * 80)
    
    return research_results

