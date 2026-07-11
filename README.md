# HCP CRM — Log Interaction Screen

AI-first Customer Relationship Management (CRM) system for pharmaceutical field representatives to log interactions with Healthcare Professionals (HCPs).

## Overview

This project implements the **Log Interaction Screen** with two input modes:

1. **Structured Form** — Traditional CRM fields (HCP, date, type, products, outcomes, follow-ups)
2. **AI Chat** — Natural-language conversation powered by a **LangGraph agent** that extracts entities, summarizes visits, and calls tools to persist data

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Redux Toolkit, Vite |
| Backend | Python 3.10+, FastAPI |
| AI Agent | LangGraph |
| LLM | Groq `gemma2-9b-it` (optional: `llama-3.3-70b-versatile`) |
| Database | PostgreSQL (Docker) or SQLite (local fallback) |
| Font | Google Inter |

## LangGraph Agent

The LangGraph agent orchestrates HCP interaction logging through a **StateGraph** with an LLM node and a ToolNode loop:

```
START → agent (LLM + tool binding) → [tool calls?] → tools → agent → END
```

**Role of the agent:**
- Parse free-text rep input into structured CRM data
- Extract entities: HCP, date, interaction type, products, outcomes, follow-ups
- Summarize visits into compliant CRM notes
- Search and disambiguate HCPs
- Confirm actions and maintain multi-turn conversation state via `MemorySaver`

### Agent Tools (6 total)

| Tool | Description |
|------|-------------|
| **log_interaction** *(required)* | Creates a new interaction record. The LLM summarizes free-text into `summary`, extracts products/outcomes, and persists to the database. |
| **edit_interaction** *(required)* | Updates fields on an existing interaction (e.g., change follow-up date or summary). |
| **search_hcp** | Finds HCPs by name, institution, specialty, or NPI. |
| **get_interaction_history** | Returns recent interactions for an HCP to provide context. |
| **schedule_follow_up** | Creates a follow-up reminder linked to an HCP/interaction. |
| **get_product_info** | Returns approved product details for compliant messaging. |

## Project Structure

```
HCP interaction/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── agent/               # LangGraph agent + tools
│   ├── routers/             # REST API routes
│   ├── models/              # SQLAlchemy models
│   └── schemas/             # Pydantic schemas
├── frontend/
│   └── src/
│       ├── components/      # Log Interaction UI
│       └── store/           # Redux slices
├── docker-compose.yml       # PostgreSQL
└── README.md
```

## Prerequisites

- Python 3.10+
- Node.js 18+
- Groq API key ([console.groq.com](https://console.groq.com))
- Docker (optional, for PostgreSQL)

## Setup & Run

### 1. Clone and configure environment

```bash
cd "D:\python_practice\HCP interaction"
copy .env.example .env
```

Edit `.env` and set your `GROQ_API_KEY`.

### 2. Database (choose one)

**Option A — PostgreSQL (recommended):**
```bash
docker compose up -d
```

**Option B — SQLite (no Docker):**
Set in `.env`:
```
DATABASE_URL=sqlite:///./hcp_crm.db
```

### 3. Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

API docs: http://localhost:8002/docs

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

App: http://localhost:5173

## Usage

### Structured Form
1. Open http://localhost:5173
2. Select the **Structured Form** tab
3. Choose an HCP, fill in interaction details, and click **Log Interaction**

### AI Chat
1. Switch to the **AI Chat** tab
2. Describe a visit naturally, e.g.:
   > "I met Dr. Sarah Chen at Memorial Cancer Center today. We discussed OncoVax Pro clinical data. She wants samples. Follow up next Friday."
3. The LangGraph agent will search for the HCP, extract fields, and call `log_interaction`

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/hcps` | List/search HCPs |
| GET | `/api/interactions` | List interactions |
| POST | `/api/interactions` | Create via form |
| PUT | `/api/interactions/{id}` | Update interaction |
| POST | `/api/chat` | Send message to LangGraph agent |
| GET | `/health` | Health check |

## Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes (for chat) | Groq API token |
| `DATABASE_URL` | No | Defaults to SQLite; use Postgres URL with Docker |