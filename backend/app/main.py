from collections import defaultdict
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import ChatIn, ChatOut, Draft
from .agent import build_graph, system_message, user_message
from . import store
from .db import engine, Base
from .models import HCP, Interaction  # noqa: F401  (register tables)
from .seed import run as seed_run

app = FastAPI(title="AIVOA HCP CRM")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# session -> running message history
_history: dict[str, list] = defaultdict(list)


@app.on_event("startup")
def _startup():
    Base.metadata.create_all(engine)
    seed_run()


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat", response_model=ChatOut)
def chat(payload: ChatIn):
    sid = payload.session_id
    store.reset_turn(sid)

    history = _history[sid]
    if not history:
        history.append(system_message())
    history.append(user_message(payload.message))

    graph = build_graph(sid)
    last_err: Exception | None = None
    result = None
    for attempt in range(2):
        try:
            result = graph.invoke({"messages": history}, {"recursion_limit": 8})
            last_err = None
            break
        except Exception as e:
            last_err = e
            if "tool_use_failed" not in str(e):
                break
    if last_err is not None or result is None:
        raise HTTPException(status_code=500, detail=f"Agent error: {last_err}")

    _history[sid] = result["messages"]
    final_ai = next((m for m in reversed(result["messages"]) if m.type == "ai" and not getattr(m, "tool_calls", None)), None)
    reply = final_ai.content if final_ai else "(no reply)"

    return ChatOut(
        reply=reply,
        draft=Draft(**store.get_draft(sid)),
        suggestions=store.get_suggestions(sid),
        saved_id=store.get_saved_id(sid),
    )


@app.post("/reset/{session_id}")
def reset(session_id: str):
    _history.pop(session_id, None)
    store._drafts.pop(session_id, None)
    store._suggestions.pop(session_id, None)
    store._saved_ids.pop(session_id, None)
    return {"ok": True}


@app.get("/draft/{session_id}", response_model=Draft)
def get_draft(session_id: str):
    return Draft(**store.get_draft(session_id))
