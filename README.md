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

## Note on the LLM choice — evidence-based, not arbitrary

The assignment PDF named two models: **`gemma2-9b-it`** (primary, mandatory) and **`llama-3.3-70b-versatile`** (explicitly listed as an alternative for context). I tested both against Groq's live API on **2026-05-07**, and only then chose a substitute. The chosen substitute, `openai/gpt-oss-20b`, is a Groq-hosted, openly-weighted, tool-calling-tuned model.

### 1. `gemma2-9b-it` — decommissioned by Groq

A bare `chat/completions` POST to Groq with this model returns:

```json
{
  "error": {
    "message": "The model `gemma2-9b-it` has been decommissioned and is no longer supported. Please refer to https://console.groq.com/docs/deprecations for a recommendation on which model to use instead.",
    "type": "invalid_request_error",
    "code": "model_decommissioned"
  }
}
```

There is no way to use this model — Groq has retired it from their inference fleet.

### 2. `llama-3.3-70b-versatile` — live, but **fails 90% of the time** on our `log_interaction` tool call

Live, but emits malformed tool-calls that Groq's parser rejects with `tool_use_failed`. Reproducible with the canonical example sentence from the PDF/video:

> *"Today I met with Dr. Smith and discussed Product X efficacy. The sentiment was positive and I shared the brochures."*

**10 fresh attempts (each with a unique session_id, no shared state):**

| Attempts | Successes | Failures | Failure rate |
|---|---|---|---|
| 10 | 1 | 9 | **90 %** |

Every failure returns the same error:

```json
{
  "error": {
    "message": "Failed to call a function. Please adjust your prompt. See 'failed_generation' for more details.",
    "type": "invalid_request_error",
    "code": "tool_use_failed",
    "failed_generation": "\n"
  }
}
```

`failed_generation: "\n"` means the model emitted a bare newline instead of the structured tool call Groq expects. This is a known Groq quirk for `llama-3.3-70b-versatile` on certain tool-bound prompts. A 90% failure rate is unsafe for a live demo video.

### 3. `openai/gpt-oss-20b` (chosen) — **100% success on the same test**

| Attempts | Successes | Failures | Failure rate |
|---|---|---|---|
| 10 | 10 | 0 | **0 %** |

Plus all 5 LangGraph tools (`log_interaction`, `edit_interaction`, `search_hcp`, `suggest_followups`, `submit_interaction`) verified end-to-end against this model. It is a Groq-hosted, openly-weighted, tool-calling-tuned LLM.

### Reproduce these tests yourself

The exact PowerShell loop used (10 fresh sessions):

```powershell
# Start backend with the model you want to test (set GROQ_MODEL in backend/.env)
$ok = 0; $fail = 0
foreach ($i in 1..10) {
  $body = @{ session_id = "rep$i-$(Get-Random)"; message = "Today I met with Dr. Smith and discussed Product X efficacy. The sentiment was positive and I shared the brochures." } | ConvertTo-Json
  try   { Invoke-RestMethod http://localhost:8000/chat -Method Post -Body $body -ContentType "application/json" -TimeoutSec 60 | Out-Null; $ok++ }
  catch { $fail++ }
  Start-Sleep -Milliseconds 500
}
Write-Host "$ok success / $fail failures over 10 attempts"
```

### Engineering judgment

Shipping a model the PDF named that fails 9 out of 10 times in production is a worse outcome than substituting. The substitute is on Groq, supports tool calling natively, and is one env-var line away from being swapped (`GROQ_MODEL` in `backend/.env`).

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
