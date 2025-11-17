# Budget Context7 Agent

An intelligent library recommendation agent that helps developers find the best libraries and frameworks for their projects.

## 🎯 What It Does

The Budget Context7 Agent:
1. **Analyzes** user queries to understand their needs
2. **Extracts** the programming language and use case
3. **Researches** using the Research Agent API
4. **Returns** structured library recommendations in JSON format

## 🏗️ Architecture (Fully Decoupled)

```
User → Budget Context7 Agent → Research Agent → SerpAPI + LLM
        (Query Refinement)      (Web Search)     (Results)
        [Port 8001]             [Port 8000]
        [Independent]           [Independent]
```

**Decoupled Design:**
- Each agent runs in its own container/process
- Communication via REST API over HTTP
- Can be deployed on different servers
- Independent scaling and updates
- Research Agent can serve multiple Budget Context7 instances

## 🚀 Quick Start

See [QUICKSTART.md](./QUICKSTART.md) for detailed setup instructions.

```bash
# 1. Start Research Agent (required dependency - runs separately)
cd "../research assistant"
docker-compose up -d
curl http://localhost:8000/health  # Verify it's running

# 2. Start Budget Context7 Agent
cd "../budget context7 agent"
cp .env.example .env  # Edit with your HUGGINGFACE_API_KEY
docker-compose up -d

# 3. Test it
curl -X POST http://localhost:8001/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "I need a web framework for building APIs"}'
```

**Note:** The agents are decoupled - Research Agent must be running for Budget Context7 Agent to work.

## 📡 API Endpoints

### POST /recommend

Get library recommendations based on user query.

**Request:**
```json
{
  "query": "I need to build a real-time dashboard"
}
```

**Response:**
```json
{
  "status": "success",
  "metadata": {
    "language": "JavaScript",
    "use_case": "real-time dashboard"
  },
  "data": {
    "results": [
      {
        "rank": 1,
        "title": "Socket.IO - Real-time Engine",
        "url": "https://socket.io",
        "summary": "Socket.IO enables real-time bidirectional communication..."
      }
    ]
  }
}
```

### GET /health

Health check endpoint.

### GET /

Service information.

## 🔧 Configuration

Environment variables (`.env` file):

```bash
# Required
HUGGINGFACE_API_KEY=your_key
SERPAPI_API_KEY=your_key

# Optional
RESEARCH_AGENT_URL=http://host.docker.internal:8000
HUGGINGFACE_API_BASE=https://router.huggingface.co/v1
LLAMA_MODEL_NAME=meta-llama/Llama-3.3-70B-Instruct
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2048
```

## 📚 Documentation

- [QUICKSTART.md](./QUICKSTART.md) - Quick setup guide
- [README.Docker.md](./README.Docker.md) - Detailed Docker deployment
- [example_client.py](./example_client.py) - Python client examples
- [test_api.py](./test_api.py) - API testing script

## 🧪 Testing

```bash
# Run test script
python test_api.py

# Or test specific query
python test_api.py "machine learning library for image processing"

# Run example client
python example_client.py
```

## 🛠️ Development

### Running Locally (without Docker)

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
export HUGGINGFACE_API_KEY=your_key
export RESEARCH_AGENT_URL=http://localhost:8000

# Run the API
uvicorn api:app --host 0.0.0.0 --port 8001

# Or run CLI version
python main.py
```

### Project Structure

```
budget context7 agent/
├── agents/
│   └── budget_context7.py      # Main agent logic
├── chains/
│   └── refine_query.py         # Query refinement chain
├── tools/
│   └── research_client.py      # Research Agent client
├── utils/
│   ├── config.py               # Configuration
│   └── logger.py               # Logging setup
├── tests/                      # Test files
├── logs/                       # Log files
├── api.py                      # FastAPI application
├── main.py                     # CLI entry point
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Docker image definition
└── docker-compose.yml          # Multi-container setup
```

## 🔗 Dependencies

- **Research Agent**: Must be running on configured URL
- **HuggingFace API**: For Llama 3.3 70B (query refinement)
- **SerpAPI**: Used by Research Agent for web search

## 🐛 Troubleshooting

**Can't connect to Research Agent:**
- Verify Research Agent is running: `curl http://localhost:8000/health`
- Check `RESEARCH_AGENT_URL` in `.env`
- For Docker: use `http://host.docker.internal:8000`

**API returns 500 errors:**
- Check logs: `docker-compose logs -f budget-context7-agent`
- Verify API keys are valid
- Ensure Research Agent is responding

**Container won't start:**
- Check if ports 8000, 8001 are available
- Verify Research Agent image exists: `docker images | grep research-agent`
- Review logs: `docker-compose logs`

## 📝 License

[Your License Here]

## 🤝 Contributing

[Contributing Guidelines Here]

