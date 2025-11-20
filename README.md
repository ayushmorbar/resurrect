# 🔮 Resurrect

> *An autonomous AI-powered code repair system that learns, adapts, and heals broken repositories.*

**Resurrect** is a full-stack monorepo combining a powerful **Backend Engine** with an elegant **Frontend Dashboard**. It leverages multi-agent AI systems to automatically diagnose, fix, and verify bugs in software repositories—then creates pull requests with the solutions.

---

## 🌟 Architecture

Resurrect is built as a **dual-layer system**:

```
┌─────────────────────────────────────────────────────────┐
│                    🎨 FRONTEND                          │
│         (Next.js Dashboard - Port 3000)                 │
│                                                         │
│  • Visual Interface for Healing Requests                │
│  • Real-time Log Streaming                             │
│  • PR Status & File Change Tracking                    │
└─────────────────────┬───────────────────────────────────┘
                      │
                      │ REST API
                      │
┌─────────────────────▼───────────────────────────────────┐
│                   ⚙️ BACKEND                            │
│        (FastAPI Engine - Port 8000)                     │
│                                                         │
│  Multi-Agent Swarm:                                     │
│  ├─ 🔭 Observer      → Runs tests in Docker sandbox    │
│  ├─ 🧠 Dispatcher    → Routes issues to specialists    │
│  ├─ 🔧 Config Analyst → Fixes dependencies & config    │
│  ├─ 🏛️ Code Architect → Solves logic & runtime errors  │
│  └─ 💉 Surgeon       → Applies patches & creates PRs   │
└─────────────────────────────────────────────────────────┘
```

### How It Works

1. **User Input** → Dashboard sends repo URL to Backend
2. **Observation** → Backend clones repo, runs tests in Docker
3. **Dispatch** → Logs analyzed, issue routed to specialist
4. **Analysis** → AI agent (via LiteLLM) generates fix plan
5. **Surgery** → Fix applied to codebase
6. **Verification** → Tests re-run to confirm success
7. **Delivery** → Branch pushed to GitHub, PR created

---

## 📁 Directory Structure

```
resurrect-engine-v1/
├── engine/                    # 🔧 FastAPI Engine
│   ├── agents/                 # AI Agent implementations
│   │   ├── observer.py         # Test runner & log collector
│   │   ├── dispatcher.py       # Error categorization router
│   │   ├── config_analyst.py   # Config & dependency fixer
│   │   ├── code_architect.py   # Logic error solver
│   │   ├── surgeon.py          # Patch applicator & Git ops
│   │   └── llm_router.py       # Multi-model LLM gateway
│   ├── main.py                 # FastAPI application entry
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile.sandbox      # Production-ready container
│   └── .env.example            # Environment variables template
│
├── dashboard/                   # 🎨 Next.js Dashboard
│   ├── app/                    # App router pages
│   │   ├── page.tsx            # Main dashboard UI
│   │   ├── layout.tsx          # Root layout
│   │   └── globals.css         # Global styles
│   ├── public/                 # Static assets
│   ├── package.json            # Node dependencies
│   └── tailwind.config.ts      # Tailwind configuration
│
├── .github/
│   └── workflows/
│       └── deploy.yml          # CI/CD pipeline
│
├── README.md                   # This file
└── CONTRIBUTING.md             # Contribution guidelines
```

---

## 🚀 Quick Start

### Prerequisites

- **Docker Desktop** (running)
- **Python 3.11+**
- **Node.js 18+** (for dashboard)
- **pnpm** (recommended) or npm
- **API Keys**:
  - `GEMINI_API_KEY` or other LLM provider
  - `GITHUB_TOKEN` (for PR creation)

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/ayushmorbar/resurrect.git
cd resurrect
```

### 2️⃣ Start the Backend (Engine)

```bash
cd engine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your API keys

# Run the server
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

**API Documentation**: Visit `http://localhost:8000/docs` for interactive Swagger UI.

### 3️⃣ Start the Frontend (Dashboard)

```bash
cd dashboard

# Install dependencies
pnpm install

# Run development server
pnpm dev
```

The dashboard will be available at `http://localhost:3000`

### 4️⃣ Heal Your First Repository

1. Open the dashboard at `http://localhost:3000`
2. Enter a repository URL (e.g., `https://github.com/username/broken-repo`)
3. Click **"Heal Repo"**
4. Watch as the AI agents diagnose and fix the issues
5. Open the generated Pull Request

---

## 🧪 Example Usage

### Via Dashboard (Recommended)
Simply paste a repo URL into the web interface and click heal.

### Via API (Advanced)

```bash
curl -X POST http://localhost:8000/heal \
  -H "Content-Type: application/json" \
  -d '{"repo_url": "https://github.com/username/broken-repo"}'
```

**Response:**
```json
{
  "status": "fixed",
  "run_id": "abc-123",
  "logs": [
    "Agent: CodeArchitect | Model: gemini-1.5-pro",
    "Patch Result: File patched successfully"
  ],
  "files_changed": ["src/index.js"],
  "pr_info": {
    "branch": "fix/resurrect-abc123",
    "pr_url": "https://github.com/username/broken-repo/pull/5"
  }
}
```

---

## 🐳 Docker Deployment

Build and run the engine as a container:

```bash
cd engine
docker build -f Dockerfile.sandbox -t resurrect-engine .
docker run -p 8000:8000 --env-file .env resurrect-engine
```

For production, use the included GitHub Actions workflow (`.github/workflows/deploy.yml`) to automatically build and deploy to Docker Hub.

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Code style guidelines
- Pull request process
- Development setup
- Testing requirements

---

## 📝 License

This project is licensed under the **Apache 2.0 License**. See [LICENSE](LICENSE) for details.

---

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/your-org/resurrect-engine/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/resurrect-engine/discussions)

---

<div align="center">

### ✨ Built with Passion

*"Code is poetry, and we are the poets. Resurrected with love, by Offbeats."*

</div>
