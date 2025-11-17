# Budget Context7 Agent - Quick Start Guide

Get the Budget Context7 Agent API running in Docker in 3 simple steps.

## Prerequisites

**Important:** The Budget Context7 Agent requires the Research Agent to be running separately.
The agents are fully decoupled - each runs independently.

## Step 1: Start the Research Agent (Required Dependency)

First, ensure the Research Agent is running:

```bash
cd "../research assistant"

# Create .env if you haven't already
cp .env.example .env
# Edit .env with your SERPAPI_API_KEY and HUGGINGFACE_API_KEY

# Start Research Agent
docker-compose up -d

# Verify it's running
curl http://localhost:8000/health
```

## Step 2: Create Environment File for Budget Context7 Agent

```bash
cd "../budget context7 agent"

# Create .env file with your API keys
cp .env.example .env
```

Edit `.env`:
```bash
# Required
HUGGINGFACE_API_KEY=your_huggingface_key_here

# Research Agent URL (default works if research agent is on localhost:8000)
RESEARCH_AGENT_URL=http://host.docker.internal:8000
```

**Note:** `host.docker.internal` allows the Docker container to reach services on your host machine (like the Research Agent).

## Step 3: Start the Budget Context7 Agent

```bash
docker-compose up -d
```

The API will be available at: http://localhost:8001

## Step 4: Verify Both Agents Are Running

```bash
# Check Research Agent
curl http://localhost:8000/health

# Check Budget Context7 Agent
curl http://localhost:8001/health
```

## Step 5: Test It

**Option A: Web Browser**
- Visit http://localhost:8001/docs for interactive API documentation

**Option B: Command Line**
```bash
# Ask for library recommendations
curl -X POST http://localhost:8001/recommend \
  -H "Content-Type: application/json" \
  -d '{"query": "I need to build a REST API with authentication"}'
```

**Option C: Test Script**
```bash
python test_api.py
```

## Example Response

```json
{
  "status": "success",
  "metadata": {
    "language": "Python",
    "use_case": "REST API with authentication"
  },
  "data": {
    "results": [
      {
        "rank": 1,
        "title": "FastAPI - Modern Python Web Framework",
        "url": "https://fastapi.tiangolo.com",
        "summary": "FastAPI is a modern, fast framework perfect for building APIs..."
      }
    ]
  }
}
```

## Stopping the Services

```bash
# Stop Budget Context7 Agent
docker-compose down

# Stop Research Agent (if needed)
cd "../research assistant"
docker-compose down
```

## Troubleshooting

**Budget Context7 agent can't reach Research Agent?**
- Ensure Research Agent is running: `curl http://localhost:8000/health`
- Check `RESEARCH_AGENT_URL` in `.env` file
- For Docker container to host: use `http://host.docker.internal:8000`
- For local development: use `http://localhost:8000`

**Container won't start?**
- Check logs: `docker-compose logs -f budget-context7-agent`
- Verify API keys in `.env` file
- Ensure port 8001 is not in use
- Remove old networks: `docker network prune`

**Network errors?**
- If you see "Network needs to be recreated": `docker-compose down && docker-compose up -d`
- Or remove the network: `docker network rm budgetcontext7agent_default`

For detailed documentation, see [README.Docker.md](./README.Docker.md)

## Architecture

```
Budget Context7 Agent (Port 8001) → Research Agent (Port 8000) → SerpAPI + LLM
    [Decoupled]                          [Decoupled]
```

Each agent runs independently and can be deployed, scaled, or updated separately.

