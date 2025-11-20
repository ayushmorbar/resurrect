# 🎨 Resurrect Dashboard (Frontend)

The **Frontend** is a sleek, cyberpunk-inspired Next.js dashboard that provides a visual interface for the Resurrect Engine. It offers real-time log streaming, file change tracking, and one-click access to generated pull requests.

---

## 🚀 Features

- **🎯 One-Click Healing**: Paste a repo URL and let AI fix it
- **📊 Real-Time Logs**: Watch the agent swarm work in real-time
- **📁 File Tracking**: See exactly which files were modified
- **🔗 PR Integration**: Direct links to GitHub pull requests
- **🌓 Dark Mode**: Cyberpunk aesthetic with emerald accents
- **⚡ Lightning Fast**: Built on Next.js 14 with Turbopack

---

## 🏗️ Tech Stack

- **Framework**: [Next.js 14](https://nextjs.org/) (App Router)
- **Language**: TypeScript (strict mode)
- **Styling**: [Tailwind CSS 4](https://tailwindcss.com/)
- **Icons**: [Lucide React](https://lucide.dev/)
- **Package Manager**: pnpm (recommended)

---

## 🛠️ Development

### Prerequisites

- Node.js 18+
- pnpm (or npm/yarn)
- Backend running on `http://localhost:8000`

### Setup

```bash
# Install dependencies
pnpm install

# Run development server
pnpm dev
```

Visit `http://localhost:3000` to see the dashboard.

### Scripts

```bash
pnpm dev       # Start development server (Turbopack)
pnpm build     # Build for production
pnpm start     # Start production server
pnpm lint      # Run ESLint
```

---

## 🎨 Design System

### Color Palette

```css
/* Primary */
--emerald-400: #34d399   /* Success, accents */
--emerald-500: #10b981   /* Primary actions */
--emerald-900: #064e3b   /* Dark backgrounds */

/* Neutral */
--slate-900:   #0f172a   /* Main background */
--slate-800:   #1e293b   /* Input backgrounds */
--slate-500:   #64748b   /* Secondary text */

/* Status */
--red-400:     #f87171   /* Errors */
--yellow-400:  #facc15   /* Loading */
--purple-600:  #9333ea   /* PR CTA */
```

### Typography

```css
font-family: 'Menlo', 'Monaco', 'Courier New', monospace;
```

### Components

#### Status Indicator
```tsx
<div className={`w-2 h-2 rounded-full ${
  status === 'loading' ? 'bg-yellow-400 animate-pulse' :
  status === 'fixed' ? 'bg-emerald-400' :
  status === 'failed' ? 'bg-red-400' :
  'bg-slate-600'
}`}></div>
```

#### Terminal Log
```tsx
<div className="bg-black border border-emerald-500/30 rounded-lg p-6">
  <div className="space-y-1">
    {logs.map((log, i) => (
      <div key={i} className="text-sm text-slate-400">
        {log}
      </div>
    ))}
  </div>
</div>
```

---

## 📡 API Integration

The dashboard communicates with the engine via REST API:

### Heal Endpoint

```tsx
const response = await fetch('http://localhost:8000/heal', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ repo_url: repoUrl }),
});

const data = await response.json();
```

### Response Handling

```tsx
if (response.ok) {
  setStatus('fixed');
  setFilesChanged(data.files_changed || []);
  setPrUrl(data.pr_info?.pr_url || null);
} else {
  setStatus('failed');
  setLogs([...logs, `ERROR: ${data.error}`]);
}
```

---

## 🧩 Component Structure

```
app/
├── page.tsx           # Main dashboard component
├── layout.tsx         # Root layout with metadata
└── globals.css        # Global styles & Tailwind directives
```

### Main Component (`page.tsx`)

```tsx
'use client';

import { useState } from 'react';

type Status = 'idle' | 'loading' | 'fixed' | 'failed';

export default function ResurrectDashboard() {
  const [repoUrl, setRepoUrl] = useState('');
  const [status, setStatus] = useState<Status>('idle');
  const [logs, setLogs] = useState<string[]>([]);
  
  const handleHealRepo = async () => {
    // API call logic
  };
  
  return (
    <div className="min-h-screen bg-slate-900">
      {/* Dashboard UI */}
    </div>
  );
}
```

---

## 🎭 UI States

### 1. Idle State
```tsx
{status === 'idle' && (
  <button>
    <Terminal /> HEAL REPO
  </button>
)}
```

### 2. Loading State
```tsx
{status === 'loading' && (
  <button disabled>
    <Loader2 className="animate-spin" />
    INITIALIZING AGENTS...
  </button>
)}
```

### 3. Success State
```tsx
{status === 'fixed' && (
  <div className="bg-emerald-900/30 border border-emerald-500">
    <CheckCircle2 /> SUCCESS: REPAIR COMPLETE
    
    {prUrl && (
      <a href={prUrl} target="_blank">
        <GitPullRequest /> Open Pull Request
      </a>
    )}
  </div>
)}
```

### 4. Error State
```tsx
{status === 'failed' && (
  <div className="bg-red-900/30 border border-red-500">
    <XCircle /> REPAIR FAILED
  </div>
)}
```

---

## 🚀 Production Build

```bash
# Build optimized bundle
pnpm build

# Start production server
pnpm start
```

The production build includes:
- Automatic code splitting
- Image optimization
- Route prefetching
- Minified CSS & JS

---

## 🎯 Future Enhancements

- [ ] WebSocket support for real-time log streaming
- [ ] Multi-repo batch healing
- [ ] Healing history dashboard
- [ ] User authentication
- [ ] Custom agent configuration UI
- [ ] Dark/light mode toggle
- [ ] Mobile-responsive design improvements

---

## 🐛 Debugging

### Common Issues

**CORS Error:**
```
Access to fetch at 'http://localhost:8000/heal' has been blocked by CORS policy
```

**Solution:** Ensure engine has CORS middleware enabled:
```python
# In engine/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Backend Not Running:**
```
TypeError: Failed to fetch
```

**Solution:** Start the engine server:
```bash
cd engine
uvicorn main:app --reload
```

---

## 🤝 Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for:
- TypeScript style guide
- Component patterns
- Testing guidelines
- PR process

---

<div align="center">

*"Code is poetry, and we are the poets. Resurrected with love, by Offbeats."*

</div>
