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
logger = get_logger("chains.syntax_helper")

# Instantiate LLM with Llama 3.3 70B via HuggingFace
llm = ChatOpenAI(
    model=LLAMA_MODEL_NAME,
    temperature=DEFAULT_TEMPERATURE,
    max_tokens=DEFAULT_MAX_TOKENS,
    base_url=HUGGINGFACE_API_BASE,
    api_key=HUGGINGFACE_API_KEY
)

# Step 1: Detect if it's a syntax question
detect_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert at analyzing developer questions.

Determine if the user's question is about:
- BASIC SYNTAX: language syntax, how to write code for basic operations (loops, conditions, functions, string manipulation, file I/O, basic data structures)
- LIBRARY RECOMMENDATION: which library/framework/tool to use for a task

Return ONLY valid JSON (no markdown, no extra text):
{{
  "is_syntax_question": true/false,
  "language": "...",
  "topic": "..."
}}

Examples:
- "how do I write a for loop in Python" → {{"is_syntax_question": true, "language": "Python", "topic": "for loop"}}
- "what's the syntax for list comprehension" → {{"is_syntax_question": true, "language": "Python", "topic": "list comprehension"}}
- "how to read a file in JavaScript" → {{"is_syntax_question": true, "language": "JavaScript", "topic": "file reading"}}
- "best web scraping library" → {{"is_syntax_question": false, "language": "Python", "topic": "web scraping"}}
- "which framework for REST API" → {{"is_syntax_question": false, "language": "Python", "topic": "REST API"}}

Return ONLY the JSON object."""),
    ("user", "Analyze this question:\n\n{query}")
])

# Step 2: Generate syntax answer
syntax_answer_prompt = ChatPromptTemplate.from_messages([
    ("system", """You are an expert programming instructor. Provide clear, concise syntax examples.

Return ONLY valid JSON (no markdown, no extra text) in this format:
{{
  "language": "...",
  "topic": "...",
  "explanation": "Brief explanation of the syntax",
  "syntax": "The actual code syntax",
  "example": "A complete working example",
  "notes": "Important notes or gotchas (optional)"
}}

Keep examples clear and practical. Use proper formatting in the strings."""),
    ("user", "Language: {language}\nTopic: {topic}\n\nProvide syntax help for: {query}")
])

# Create chains
detect_chain = detect_prompt | llm
syntax_answer_chain = syntax_answer_prompt | llm


def is_syntax_question(query: str) -> dict:
    """
    Determine if the query is about basic syntax.
    
    Args:
        query: User's question
        
    Returns:
        dict: Contains 'is_syntax_question', 'language', 'topic'
    """
    logger.info(f"🔍 Analyzing if query is about syntax: '{query}'")
    
    try:
        response = detect_chain.invoke({"query": query})
        result = json.loads(response.content)
        
        logger.info(f"✅ Analysis result: {result}")
        return result
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse detection response: {e}")
        logger.error(f"Response content: {response.content}")
        
        # Default to not a syntax question if parsing fails
        return {
            "is_syntax_question": False,
            "language": "Python",
            "topic": query
        }
    
    except Exception as e:
        logger.error(f"❌ Error detecting query type: {e}", exc_info=True)
        return {
            "is_syntax_question": False,
            "language": "Python",
            "topic": query
        }


def generate_syntax_help(query: str, language: str, topic: str) -> str:
    """
    Generate syntax help for basic programming questions.
    
    Args:
        query: User's question
        language: Programming language
        topic: Specific topic/concept
        
    Returns:
        str: JSON string with syntax help
    """
    logger.info(f"📝 Generating syntax help for {language} - {topic}")
    
    try:
        response = syntax_answer_chain.invoke({
            "query": query,
            "language": language,
            "topic": topic
        })
        
        # Parse to validate it's proper JSON
        result = json.loads(response.content)
        
        logger.info(f"✅ Syntax help generated successfully")
        logger.debug(f"Result: {json.dumps(result, indent=2)[:200]}...")
        
        # Return in a consistent format
        return json.dumps({
            "status": "success",
            "type": "syntax_help",
            "data": result
        })
        
    except json.JSONDecodeError as e:
        logger.error(f"❌ Failed to parse syntax help response: {e}")
        logger.error(f"Response content: {response.content}")
        
        # Return error in consistent format
        return json.dumps({
            "status": "error",
            "type": "syntax_help",
            "message": "Failed to generate syntax help"
        })
    
    except Exception as e:
        logger.error(f"❌ Error generating syntax help: {e}", exc_info=True)
        
        return json.dumps({
            "status": "error",
            "type": "syntax_help",
            "message": f"Error: {str(e)}"
        })

