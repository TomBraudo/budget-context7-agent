# Budget Context7 Agent - Docker Deployment

This guide explains how to deploy the Budget Context7 Agent as a containerized microservice using Docker.

## Overview

The Budget Context7 Agent helps users find library recommendations by:
1. Analyzing user queries to extract use case and programming language
2. Calling the Research Agent API with optimized search queries
3. Returning structured library recommendations

## Architecture (Decoupled Services)

```
User Request → Budget Context7 Agent (port 8001)
                      ↓ HTTP Call
              Research Agent (port 8000)
                      ↓
                  SerpAPI + Llama 3.3 70B
```

**Key Points:**
- Each agent runs in its own container independently
- They communicate via HTTP REST API
- Can be deployed on different machines/servers
- Each can be scaled, updated, or restarted independently

## Prerequisites

- Docker and Docker Compose installed
- Research Agent image built or running
- API keys for:
  - HuggingFace (for Llama 3.3 70B)
  - SerpAPI (for Research Agent)

## Setup

### 1. Start Research Agent First (Required Dependency)

The Budget Context7 Agent is decoupled from the Research Agent but depends on it being available.

```bash
cd "../research assistant"

# Create .env with your keys
cp .env.example .env
# Edit with SERPAPI_API_KEY and HUGGINGFACE_API_KEY

# Start the Research Agent
docker-compose up -d

# Verify it's running
curl http://localhost:8000/health
```

### 2. Environment Configuration for Budget Context7 Agent

```bash
cd "../budget context7 agent"
```

Create a `.env` file:

```bash
# API Keys (Required)
HUGGINGFACE_API_KEY=your_huggingface_key_here
SERPAPI_API_KEY=your_serpapi_key_here

# Research Agent Configuration
RESEARCH_AGENT_URL=http://host.docker.internal:8000

# HuggingFace Configuration (Optional)
HUGGINGFACE_API_BASE=https://router.huggingface.co/v1
LLAMA_MODEL_NAME=meta-llama/Llama-3.3-70B-Instruct

# LLM Configuration (Optional)
DEFAULT_TEMPERATURE=0.7
DEFAULT_MAX_TOKENS=2048
```

### 3. Deploy Budget Context7 Agent

**Option A: Using docker-compose (Recommended)**

```bash
docker-compose up -d
```

This starts only the Budget Context7 Agent (Research Agent runs separately).

**Option B: Using Docker directly**

```bash
docker build -t budget-context7-agent .
docker run -d \
  -p 8001:8001 \
  --env-file .env \
  --add-host host.docker.internal:host-gateway \
  -v $(pwd)/logs:/app/logs \
  --name budget-context7-agent \
  budget-context7-agent
```

## API Usage

### Health Check

```bash
curl http://localhost:8001/health
```

### Library Recommendation Endpoint

**Request:**
```bash
curl -X POST http://localhost:8001/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "I need to scrape websites and extract data"}'
```

**Response:**
```json
{
  "status": "success",
  "metadata": {
    "language": "Python",
    "use_case": "web scraping and data extraction"
  },
  "data": {
    "results": [
      {
        "rank": 1,
        "title": "Beautiful Soup - Web Scraping Library",
        "url": "https://www.crummy.com/software/BeautifulSoup/",
        "summary": "Beautiful Soup is a Python library for pulling data..."
      },
      {
        "rank": 2,
        "title": "Scrapy - Web Crawling Framework",
        "url": "https://scrapy.org/",
        "summary": "Scrapy is a fast high-level web crawling framework..."
      }
    ]
  }
}
```

### Interactive API Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

## Example Queries

```bash
# Web development
curl -X POST http://localhost:8001/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "build a real-time chat application"}'

# Data science
curl -X POST http://localhost:8001/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "visualize time series data in JavaScript"}'

# Machine learning
curl -X POST http://localhost:8001/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "I need to train a neural network"}'
```

## Container Management

### View Logs
```bash
# Budget Context7 Agent logs
docker-compose logs -f budget-context7-agent

# Or view directly
docker logs -f budget-context7-agent

# Research Agent logs (in separate terminal/directory)
cd "../research assistant"
docker-compose logs -f research-agent
```

### Stop Services
```bash
# Stop Budget Context7 Agent
docker-compose down

# Stop Research Agent (separate command)
cd "../research assistant"
docker-compose down
```

### Restart Services
```bash
# Restart Budget Context7 Agent
docker-compose restart

# Restart Research Agent (if needed)
cd "../research assistant"
docker-compose restart
```

### Rebuild After Code Changes
```bash
docker-compose up -d --build
```

## Health Monitoring

Both containers include health checks. Check status:

```bash
docker ps
# Look for "(healthy)" in the STATUS column
```

## Integration with Other Services

Other services can call this agent:

```python
import requests

response = requests.post(
    "http://localhost:8001/recommend",
    json={"query": "I need a Python web framework for APIs"}
)

if response.status_code == 200:
    data = response.json()
    results = data["data"]["results"]
    language = data["metadata"]["language"]
    
    print(f"Recommendations for {language}:")
    for result in results:
        print(f"  {result['rank']}. {result['title']}")
        print(f"     {result['url']}")
```

## Network Configuration

### Docker Network Communication (Decoupled Architecture)

Since the agents are decoupled, they communicate over HTTP. The Budget Context7 Agent needs to reach the Research Agent:

**Default Configuration:**
- Research Agent runs on host at `localhost:8000`
- Budget Context7 Agent (in Docker) uses `host.docker.internal:8000` to reach it

**Configuration Options:**

```bash
# Research Agent on host machine (default)
RESEARCH_AGENT_URL=http://host.docker.internal:8000

# Research Agent on same Docker network (if you put them on one)
RESEARCH_AGENT_URL=http://research-agent:8000

# Research Agent on remote server (fully decoupled deployment)
RESEARCH_AGENT_URL=http://your-server.com:8000

# Research Agent on cloud/production
RESEARCH_AGENT_URL=https://research-agent.yourdomain.com
```

**Linux Users:** If `host.docker.internal` doesn't work, add to `/etc/hosts`:
```
127.0.0.1 host.docker.internal
```

## Troubleshooting

### Budget Context7 can't reach Research Agent

**Symptoms:** Errors like "Could not connect to Research Agent"

**Solutions:**
1. Verify Research Agent is running: `curl http://localhost:8000/health`
2. Check `RESEARCH_AGENT_URL` in `.env`
3. For Docker Desktop: use `http://host.docker.internal:8000`
4. Check docker network: `docker network inspect budget-context7-agent_default`

### Container won't start

- Check logs: `docker-compose logs budget-context7-agent`
- Verify API keys in `.env` file
- Ensure port 8001 is not in use
- Verify Research Agent image exists: `docker images | grep research-agent`

### API returns 500 errors

- Check application logs in `./logs/` directory
- Verify HuggingFace API key is valid
- Check Research Agent is responding
- Verify network connectivity between containers

### Research Agent dependency issues

If Research Agent image doesn't exist:
```bash
cd "../research assistant"
docker build -t research-agent:latest .
cd "../budget context7 agent"
docker-compose up -d
```

## Performance Tips

1. **First request may be slow**: HuggingFace models need to warm up
2. **Increase timeout**: For slow connections, increase request timeout
3. **Cache results**: Consider caching common queries
4. **Scale horizontally**: Run multiple instances behind a load balancer

## Security Considerations

1. **API Keys**: Never commit `.env` files
2. **Network isolation**: Use Docker networks for inter-service communication
3. **Rate limiting**: Consider adding rate limiting for production
4. **Authentication**: Add API authentication for production deployments

