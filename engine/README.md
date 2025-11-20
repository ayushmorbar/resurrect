# 🔧 Resurrect Engine (Backend)

The **Backend** is the heart of Resurrect—a multi-agent AI system built with FastAPI that autonomously diagnoses, fixes, and verifies code bugs in sandboxed Docker environments.

---

## 🏗️ Architecture

### Multi-Agent Swarm

The engine uses a **collaborative agent architecture** where specialized AI agents work together to solve different types of problems:

```
┌─────────────┐
│   Request   │
│  (repo_url) │
└──────┬──────┘
       │
       ▼
┌─────────────────┐
│   🔭 Observer   │  ← Runs tests in Docker, captures logs
└────────┬────────┘
         │ (logs)
         ▼
┌─────────────────┐
│  🧠 Dispatcher  │  ← Categorizes error (CONFIG_FAIL vs CODE_LOGIC_FAIL)
└────────┬────────┘
         │ (agent assignment)
         ▼
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼────┐
│ 🔧   │  │  🏛️   │
│Config│  │ Code  │  ← Specialist agents analyze & generate fix plans
│Analyst  CodeArchitect
└───┬──┘  └──┬────┘
    │         │
    └────┬────┘
         │ (fix plan)
         ▼
┌─────────────────┐
│   💉 Surgeon    │  ← Applies patch, commits, pushes to GitHub
└─────────────────┘
```

### Agent Descriptions

| Agent | Role | Complexity | Model Used |
|-------|------|------------|------------|
| **Observer** | Runs tests in Docker sandbox | N/A | N/A |
| **Dispatcher** | Routes issues based on error type | Low | Rule-based |
| **ConfigAnalyst** | Fixes dependency & config issues | Low | Fast LLMs (Gemini Flash, DeepSeek) |
| **CodeArchitect** | Solves logic errors & runtime bugs | High | Reasoning LLMs (Gemini Pro, GPT-4) |
| **Surgeon** | Applies patches & creates PRs | N/A | N/A |
| **LLMRouter** | Manages multi-model fallback | N/A | LiteLLM |

---

## 📡 API Reference

### Base URL
```
http://localhost:8000
```

### Endpoints

#### `POST /heal`

Heals a broken repository.

**Request:**
```json
{
  "repo_url": "https://github.com/username/broken-repo"
}
```

**Response (Success):**
```json
{
  "status": "fixed",
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "logs": [
    "Attempt 1 Logs: npm ERR! Test failed...",
    "Agent: CodeArchitect | Model: gemini/gemini-1.5-pro-latest",
    "Patch Result: File patched successfully"
  ],
  "files_changed": ["src/math.js"],
  "pr_info": {
    "branch": "fix/resurrect-550e8400",
    "pr_url": "https://github.com/username/broken-repo/pull/new/fix/resurrect-550e8400"
  }
}
```

**Response (Failure):**
```json
{
  "status": "failed",
  "run_id": "550e8400-e29b-41d4-a716-446655440000",
  "logs": [
    "Attempt 1 Logs: ...",
    "Analysis Error: Failed to parse JSON from LLM response"
  ],
  "files_changed": [],
  "pr_info": null
}
```

#### `GET /docs`

Interactive Swagger UI for API exploration.

---

## 🛠️ Development

### Prerequisites

- Python 3.11+
- Docker Desktop (running)
- API Keys:
  - `GEMINI_API_KEY` (primary)
  - Optional: `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` (for fallback)
  - `GITHUB_TOKEN` (for PR creation)

### Setup

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your keys
```

### Environment Variables

```env
# Required
GEMINI_API_KEY=your_gemini_api_key_here
GITHUB_TOKEN=your_github_pat_here

# Optional (for multi-model fallback)
OPENAI_API_KEY=your_openai_key_here
ANTHROPIC_API_KEY=your_anthropic_key_here
```

### Running

```bash
# Development mode (auto-reload)
uvicorn main:app --reload

# Production mode (using Gunicorn)
gunicorn main:app --bind 0.0.0.0:8000 --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

### Docker

```bash
# Build image
docker build -f Dockerfile.sandbox -t resurrect-engine .

# Run container
docker run -p 8000:8000 --env-file .env resurrect-engine
```

---

## 🧪 Testing

The Observer agent runs tests in a sandboxed Docker environment to ensure:
- **Isolation**: No impact on host system
- **Consistency**: Same environment every time
- **Safety**: Untrusted code cannot escape

### Sandbox Environment

The `Dockerfile.sandbox` includes:
- Python 3.11
- Node.js 18 + pnpm
- Playwright (for browser testing)
- Build tools (git, make, g++)

---

## 🧠 LLM Integration

### Supported Models

The engine uses **LiteLLM** for multi-model support:

**Fast Models** (Config fixes):
- `gemini/gemini-1.5-flash`
- `deepseek-coder`

**Reasoning Models** (Logic fixes):
- `gemini/gemini-1.5-pro-latest`
- `gpt-4o-2024-05-13`

### Fallback Logic

If a model fails (e.g., rate limit, timeout), the system automatically tries the next model in the tier:

```python
for model in candidate_models:
    try:
        response = completion(model=model, messages=messages)
        return response
    except Exception:
        continue  # Try next model
```

---

## 📁 File Structure

```
engine/
├── agents/
│   ├── observer.py          # Docker test runner
│   ├── dispatcher.py        # Error categorization
│   ├── config_analyst.py    # Config fixer (low complexity)
│   ├── code_architect.py    # Logic fixer (high complexity)
│   ├── surgeon.py           # Patch applicator & Git ops
│   └── llm_router.py        # Multi-model LLM gateway
├── main.py                  # FastAPI application
├── requirements.txt         # Python dependencies
├── Dockerfile.sandbox       # Production container
├── .env.example             # Environment template
└── .dockerignore           # Docker build exclusions
```

---

## 🔄 Workflow Example

1. **User Request**: `POST /heal` with repo URL
2. **Clone**: Repo copied to `temp_workspaces/{uuid}/`
3. **Observe**: Observer runs `npm test` in Docker
4. **Dispatch**: Logs analyzed → `CODE_LOGIC_FAIL` → Route to `CodeArchitect`
5. **Analyze**: CodeArchitect sends logs + code to `gemini-1.5-pro`
6. **Plan**: LLM returns JSON:
   ```json
   {
     "target_file": "src/math.js",
     "code_to_replace": "return x - y;",
     "replacement_code": "return x + y;",
     "explanation": "Fixed subtraction that should be addition"
   }
   ```
7. **Patch**: Surgeon applies the fix
8. **Verify**: Observer re-runs tests
9. **Deliver**: If successful, Surgeon pushes branch and returns PR URL

---

## 🚀 Production Deployment

### Using Docker Hub

The GitHub Actions workflow (`.github/workflows/deploy.yml`) automatically builds and pushes the image on every push to `main`.

```bash
# Pull from Docker Hub
docker pull yourusername/resurrect-sandbox:latest

# Run
docker run -p 8000:8000 --env-file .env yourusername/resurrect-sandbox:latest
```

### Environment Platforms

Deploy to:
- **Railway**: Connect GitHub repo, set env vars
- **Render**: Web Service from Dockerfile
- **Fly.io**: `fly launch` with Dockerfile
- **AWS ECS**: Use Dockerfile.sandbox

---

## 🐛 Debugging

### Enable Verbose Logging

```python
# In llm_router.py
litellm.verbose = True  # See all API calls
```

### Check Docker Logs

```bash
docker logs <container_id>
```

### Test Individual Agents

```python
from agents.dispatcher import Dispatcher

dispatcher = Dispatcher()
result = dispatcher.analyze_and_dispatch(logs, repo_path)
print(result)  # {"category": "CODE_LOGIC_FAIL", "agent": "CodeArchitect", ...}
```

---

## 🤝 Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for development setup, style guides, and PR process.

---

<div align="center">

*"Code is poetry, and we are the poets. Resurrected with love, by Offbeats."*

</div>
