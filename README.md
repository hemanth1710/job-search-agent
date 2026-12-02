# 🤖 Job Search Agent

An AI-powered job search and application platform built with **LangGraph + Gemini** (backend) and **React + Vite** (frontend).

## Features

- 🔍 **Multi-source search** — LinkedIn, Indeed, RemoteOK in parallel
- 🧠 **AI match scoring** — Gemini ranks jobs against your resume (0–100)
- 📝 **Auto cover letter** — Gemini writes tailored cover letters on apply
- 📊 **Application tracker** — 5-stage pipeline (discovered → offer)
- 💰 **Salary & remote filters** — built into the LangGraph agent

## Quick Start

### Backend (FastAPI + LangGraph)

```bash
cd backend
cp .env.example .env   # Add your API keys
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173
```

## Environment Variables

```env
GEMINI_API_KEY=your_key    # AI ranking + cover letters
GEEKFLARE_API_KEY=your_key # Real Indeed + LinkedIn results (optional, 500 free credits/month, no CC needed)
```

> Works fully with mock data if no API keys are set.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, Vite, Tailwind CSS, Zustand, React Query |
| Backend | Python, FastAPI, LangGraph, LangChain |
| AI | Google Gemini Flash |
| Database | SQLite (async via SQLAlchemy) |
| Job Sources | RemoteOK API (free, no key), Geekflare SERP API (Indeed + LinkedIn) |

## Learning & Experiment Logs

- [AI Behavior & Guardrail Experiments Log](docs/ai-behavior-experiments.md) — captured `curl` requests, responses, and lessons on Reflection Loops, Out-of-Domain Prompts, Prompt Injection, and Heuristic Bypass.
