# Syntax Help Examples

The Budget Context7 Agent now intelligently detects basic syntax questions and answers them directly without calling the Research Agent. This makes responses **faster** and **more cost-effective** for simple queries.

## How It Works

The agent analyzes your question and routes it to one of two paths:

### Path 1: Syntax Help (Fast) ⚡
- **Detects**: Basic programming syntax questions
- **Examples**: loops, conditions, functions, string operations, file I/O
- **Response Time**: ~2-5 seconds
- **No External Calls**: Generates answer directly using LLM
- **Response Type**: `"syntax_help"`

### Path 2: Library Recommendations (Research) 📚
- **Detects**: Questions about which library/framework to use
- **Examples**: "best web scraping library", "which framework for APIs"
- **Response Time**: ~10-30 seconds
- **External Calls**: Research Agent → SerpAPI → Web Search
- **Response Type**: `"library_recommendation"`

## Syntax Help Examples

### Example 1: For Loop
**Query:**
```json
{
  "query": "how do I write a for loop in Python"
}
```

**Response:**
```json
{
  "status": "success",
  "type": "syntax_help",
  "data": {
    "language": "Python",
    "topic": "for loop",
    "explanation": "A for loop in Python iterates over a sequence (list, tuple, string, etc.)",
    "syntax": "for item in sequence:\n    # code block",
    "example": "for i in range(5):\n    print(i)\n\n# Output: 0, 1, 2, 3, 4",
    "notes": "Use range() for numeric iterations, or iterate directly over lists/strings"
  }
}
```

### Example 2: List Comprehension
**Query:**
```json
{
  "query": "what's the syntax for list comprehension in Python"
}
```

**Response:**
```json
{
  "status": "success",
  "type": "syntax_help",
  "data": {
    "language": "Python",
    "topic": "list comprehension",
    "explanation": "List comprehension provides a concise way to create lists",
    "syntax": "[expression for item in iterable if condition]",
    "example": "# Square all even numbers\nsquares = [x**2 for x in range(10) if x % 2 == 0]\nprint(squares)  # [0, 4, 16, 36, 64]",
    "notes": "More readable and faster than traditional for loops for simple transformations"
  }
}
```

### Example 3: String Methods
**Query:**
```json
{
  "query": "how to split a string in JavaScript"
}
```

**Response:**
```json
{
  "status": "success",
  "type": "syntax_help",
  "data": {
    "language": "JavaScript",
    "topic": "string split",
    "explanation": "The split() method divides a string into an array of substrings",
    "syntax": "string.split(separator, limit)",
    "example": "const text = 'hello,world,test';\nconst parts = text.split(',');\nconsole.log(parts);  // ['hello', 'world', 'test']",
    "notes": "If separator is empty string, splits every character"
  }
}
```

### Example 4: File Reading
**Query:**
```json
{
  "query": "how to read a file in Python"
}
```

**Response:**
```json
{
  "status": "success",
  "type": "syntax_help",
  "data": {
    "language": "Python",
    "topic": "file reading",
    "explanation": "Use the open() function with a context manager to safely read files",
    "syntax": "with open(filename, mode) as file:\n    content = file.read()",
    "example": "with open('data.txt', 'r') as f:\n    content = f.read()\n    print(content)\n\n# Or read line by line:\nwith open('data.txt', 'r') as f:\n    for line in f:\n        print(line.strip())",
    "notes": "Using 'with' automatically closes the file. Mode 'r' = read, 'w' = write, 'a' = append"
  }
}
```

## Library Recommendation Examples (Still Uses Research Agent)

### Example 1: Web Scraping Library
**Query:**
```json
{
  "query": "best Python library for web scraping"
}
```

**Response:**
```json
{
  "status": "success",
  "type": "library_recommendation",
  "metadata": {
    "language": "Python",
    "use_case": "web scraping"
  },
  "data": {
    "results": [
      {
        "rank": 1,
        "title": "Beautiful Soup - Web Scraping Library",
        "url": "https://www.crummy.com/software/BeautifulSoup/",
        "summary": "Beautiful Soup is a Python library for pulling data from HTML and XML files..."
      }
    ]
  }
}
```

## Testing in Postman

Import the updated Postman collection (`Budget_Context7_Agent.postman_collection.json`) which now includes:

**Syntax Help Requests:**
- Syntax - For Loop
- Syntax - List Comprehension
- Syntax - Read File JavaScript

**Library Recommendation Requests:**
- Recommend - REST API
- Recommend - Web Scraping
- Recommend - Real-time Chat
- Recommend - Machine Learning
- Recommend - Data Visualization

## Benefits

### For Syntax Questions:
- ⚡ **Faster**: 2-5 seconds vs 10-30 seconds
- 💰 **Cheaper**: No SerpAPI calls
- 🎯 **More Accurate**: Direct LLM response for syntax
- 📚 **Better Format**: Structured syntax examples

### For Library Questions:
- 🔍 **Comprehensive**: Real web search results
- 🆕 **Up-to-date**: Latest library information
- 🌐 **Contextual**: Links to documentation
- 📊 **Multiple Options**: Top 5 recommendations

## Query Classification Examples

| Query | Classification | Reason |
|-------|---------------|---------|
| "how do I write a for loop" | Syntax Help | Basic language syntax |
| "list comprehension syntax" | Syntax Help | Basic language feature |
| "read file in Node.js" | Syntax Help | Basic I/O operation |
| "best web framework" | Library Rec | Choosing between libraries |
| "web scraping library" | Library Rec | Which tool to use |
| "REST API framework" | Library Rec | Framework selection |

## Performance Comparison

| Query Type | Response Time | API Calls | Cost |
|------------|---------------|-----------|------|
| Syntax Help | 2-5 seconds | 1 (LLM only) | Low |
| Library Rec | 10-30 seconds | 3+ (LLM + Research + SerpAPI) | Higher |

The intelligent routing saves time and money while providing better answers! 🎉

