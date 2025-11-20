# Contributing to Resurrect

First off, thank you for considering contributing to Resurrect! 🎉 We're building something special here—an autonomous code healing system that pushes the boundaries of AI-assisted development.

This document provides guidelines for contributing to both the **Backend Engine** and **Frontend Dashboard**. Whether you're fixing bugs, adding features, or improving documentation, we appreciate your help.

---

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Backend Development](#engine-development)
- [Frontend Development](#dashboard-development)
- [Pull Request Process](#pull-request-process)
- [Style Guides](#style-guides)

---

## 🤝 Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code. Please report unacceptable behavior to the project maintainers.

**TL;DR**: Be respectful, inclusive, and constructive. We're all here to build something amazing together.

---

## 🎯 How Can I Contribute?

### Reporting Bugs

Found a bug? Help us squash it!

- **Use a clear and descriptive title** for the issue
- **Describe the exact steps to reproduce the problem**
- **Provide specific examples** (repo URLs that fail, API requests, etc.)
- **Describe the behavior you observed** and what you expected
- **Include screenshots or logs** if applicable

### Suggesting Enhancements

Have an idea for a new feature or improvement?

- **Use a clear and descriptive title**
- **Provide a detailed description** of the suggested enhancement
- **Explain why this enhancement would be useful**
- **List any potential drawbacks or challenges**

### Contributing Code

Ready to write some code? Awesome! Follow these steps:

1. **Fork the repo** and create your branch from `main`
2. **Set up your development environment** (see below)
3. **Make your changes** following our style guides
4. **Test thoroughly** (both engine and dashboard if applicable)
5. **Submit a pull request**

---

## 🛠️ Development Setup

### Backend (Engine)

```bash
cd engine

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Add your API keys to .env

# Run the server
uvicorn main:app --reload
```

### Frontend (Dashboard)

```bash
cd dashboard

# Install dependencies (using pnpm recommended)
pnpm install

# Run development server
pnpm dev
```

### Full Stack Development

For full-stack development, run both servers simultaneously in separate terminals.

---

## 🐍 Backend Development

### Project Structure

```
engine/
├── agents/           # AI agent implementations
├── main.py          # FastAPI application
└── requirements.txt # Dependencies
```

### Adding a New Agent

1. Create a new file in `agents/` (e.g., `agents/my_agent.py`)
2. Implement the agent class with appropriate methods
3. Import and initialize in `main.py`
4. Update the `Dispatcher` routing logic if needed
5. Add tests and documentation

### Testing Backend

```bash
# Run tests (when available)
pytest

# Check code formatting
black --check .

# Run linter
flake8
```

### Backend Style Guide

- **Formatting**: Use [Black](https://github.com/psf/black) with default settings
- **Linting**: Follow [PEP 8](https://pep8.org/)
- **Docstrings**: Use Google-style docstrings for all functions and classes
- **Type Hints**: Use type annotations for function parameters and return values
- **Error Handling**: Use try/except with specific exceptions, avoid bare `except:`

**Example:**

```python
def analyze_logs(self, logs: str, repo_path: str) -> tuple[dict, str]:
    """
    Analyzes error logs and generates a fix plan.

    Args:
        logs: The test failure logs
        repo_path: Absolute path to the repository

    Returns:
        A tuple of (plan_dict, model_name)
    """
    ...
```

---

## ⚛️ Frontend Development

### Project Structure

```
dashboard/
├── app/              # Next.js app router
│   ├── page.tsx     # Main dashboard
│   └── layout.tsx   # Root layout
├── public/          # Static assets
└── package.json     # Dependencies
```

### Adding a New Component

1. Create component in `app/components/` (if creating shared components)
2. Use TypeScript for type safety
3. Follow the existing styling patterns (Tailwind + custom CSS)
4. Ensure responsiveness
5. Test in multiple browsers

### Testing Frontend

```bash
# Run Next.js development server
pnpm dev

# Build for production (checks for errors)
pnpm build

# Run linter
pnpm lint
```

### Frontend Style Guide

- **Framework**: Next.js 14+ (App Router)
- **Language**: TypeScript (strict mode)
- **Styling**: Tailwind CSS + CSS Modules for complex components
- **Components**: Functional components with hooks
- **State Management**: React hooks (useState, useEffect, etc.)
- **Naming**: PascalCase for components, camelCase for functions/variables

**Example:**

```tsx
'use client';

import { useState } from 'react';

export default function MyComponent() {
  const [state, setState] = useState<string>('');

  const handleAction = () => {
    // Implementation
  };

  return (
    <div className="container">
      {/* JSX */}
    </div>
  );
}
```

---

## 🚀 Pull Request Process

1. **Update Documentation**: If you change functionality, update the README
2. **Follow Style Guides**: Ensure code passes linting and formatting checks
3. **Write Clear Commit Messages**: Use present tense ("Add feature" not "Added feature")
4. **Keep PRs Focused**: One feature/fix per PR when possible
5. **Add Tests**: If adding new functionality, include tests
6. **Update Changelog**: Add a brief note about your changes

### Commit Message Format

```
<type>: <subject>

<body>

<footer>
```

**Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore`

**Example:**
```
feat: add retry logic to LLM router

Implemented exponential backoff for failed API calls to improve
reliability when external LLM services are under load.

Closes #123
```

---

## 📖 Style Guides

### Python (Backend)

- **Formatter**: Black (line length: 88)
- **Linter**: Flake8
- **Import Order**: Standard library → Third-party → Local
- **Docstrings**: Google-style
- **Type Hints**: Always use for function signatures

### TypeScript/React (Frontend)

- **Formatter**: Prettier (via Next.js ESLint config)
- **Linter**: ESLint (Next.js defaults)
- **Naming**: PascalCase for components, camelCase otherwise
- **File Structure**: One component per file
- **Exports**: Use default exports for pages/components

---

## 🧪 Testing Guidelines

### Backend
- Write unit tests for agent logic
- Mock external API calls (LLM, GitHub)
- Test error handling paths
- Aim for >80% coverage on critical paths

### Frontend
- Test user interactions
- Verify API integration
- Check responsive design
- Test error states

---

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Tailwind CSS](https://tailwindcss.com/)
- [LiteLLM Documentation](https://docs.litellm.ai/)

---

## 🙏 Thank You

Every contribution, no matter how small, helps make Resurrect better. We're grateful for your time and expertise.

---

<div align="center">

*"Code is poetry, and we are the poets. Resurrected with love, by Offbeats."*

</div>
