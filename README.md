# AIVOA HCP CRM — Log Interaction (Round 1 Assignment)

AI-first CRM screen for pharmaceutical field reps to log meetings with Healthcare Professionals (HCPs).
The left panel is a **read-only** form; the right panel is an **AI chat** that fills, edits, persists,
searches, and suggests follow-ups via 5 LangGraph tools backed by Groq `gemma2-9b-it`.

## Stack

| Layer | Tech |
|---|---|
| Frontend | React 18 + TypeScript + Vite + Redux Toolkit, Inter font |
| Backend | Python 3.11 + FastAPI |
| AI Agent | **LangGraph** (StateGraph + ToolNode) |
| LLM | **Groq** `gemma2-9b-it` (fallback `llama-3.3-70b-versatile`) |
| Database | **PostgreSQL 16** via Docker |

> **Note on the model choice.** The assignment PDF mandates Groq `gemma2-9b-it`. As of May 2026, Groq has **decommissioned** that model — the API returns `400 model_decommissioned`. The PDF explicitly suggested `llama-3.3-70b-versatile` as an additional option ("You may also consider llama-3.3-70b-versatile for context"), so we use it as the primary model. The model name is configurable via the `GROQ_MODEL` env var — change one line to switch.

## The 5 LangGraph tools

1. **`log_interaction`** — extracts entities from a free-text note and fills the form.
2. **`edit_interaction`** — applies partial updates to specific fields only.
3. **`search_hcp`** — fuzzy search the HCP directory in Postgres.
4. **`suggest_followups`** — generates 3 concrete follow-up actions for the AI Suggested panel.
5. **`submit_interaction`** — persists the draft to the `interactions` table.

## Run locally (Windows)

```powershell
# 1. Postgres
docker compose up -d

# 2. Backend
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env   # then put your Groq key in .env
uvicorn app.main:app --reload --port 8000

# 3. Frontend (new terminal)
cd frontend
npm install
npm run dev   # http://localhost:5173
```

## Demo flow (matches the assignment video)

1. **Log:** _"Today I met with Dr. Smith and discussed Product X efficacy. Sentiment was positive and I shared brochures."_ → form auto-fills.
2. **Edit:** _"Sorry, the name was actually Dr. John and the sentiment was negative."_ → only those two fields update.
3. **Search:** _"Did I mean Dr. John Smith or Dr. John Doe?"_ → agent calls `search_hcp`.
4. **Suggest:** _"What follow-ups should I plan?"_ → 3 actions appear in the AI Suggested panel.
5. **Submit:** click **Log** (or type _"save it"_) → row written to Postgres, id returned.

## Project layout

```
backend/
  app/
    main.py        FastAPI + /chat endpoint
    agent.py       LangGraph StateGraph
    tools.py       5 @tool functions
    store.py       in-memory per-session draft
    db.py models.py seed.py schemas.py
frontend/
  src/
    App.tsx                  split layout
    components/
      InteractionForm.tsx    read-only form
      ChatPanel.tsx          messages + composer
    store.ts                 single applyPatch reducer
    api.ts
docker-compose.yml           Postgres only
```
