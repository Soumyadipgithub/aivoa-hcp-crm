"""The five LangGraph tools. Each tool mutates the per-session draft via store.py."""
from __future__ import annotations
import os
import json
from datetime import date
from typing import Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from sqlalchemy import or_

from . import store
from .db import SessionLocal
from .models import HCP, Interaction


def _llm() -> ChatGroq:
    return ChatGroq(model=os.getenv("GROQ_MODEL", "gemma2-9b-it"), temperature=0.1)


_EXTRACT_SYS = (
    "You extract structured fields from a sales rep's free-text note about a meeting "
    "with a healthcare professional (HCP). Return a JSON object with ONLY these keys "
    "(omit any you cannot infer; never invent values): "
    "hcp_name (string), interaction_type (one of: Meeting, Call, Email, Event), "
    "date (YYYY-MM-DD; resolve relative dates against today={today}), "
    "time (HH:MM 24h), attendees (array of strings), topics (string), "
    "materials (array of strings; e.g. brochures, PDFs shared), "
    "samples (array of strings; physical product samples handed over), "
    "sentiment (one of: positive, neutral, negative), "
    "outcomes (string), follow_ups (array of strings). "
    "Output JSON only, no prose."
)


def _parse_json_response(raw: str) -> dict:
    """Strip markdown code fences and parse JSON from LLM response."""
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except Exception:
        return {}


def _extract_fields(text: str) -> dict:
    today = date.today().isoformat()
    msg = [
        {"role": "system", "content": _EXTRACT_SYS.format(today=today)},
        {"role": "user", "content": text},
    ]
    raw = _llm().invoke(msg).content.strip()
    return _parse_json_response(raw)


def make_tools(session_id: str):
    @tool
    def log_interaction(note: str) -> str:
        """Log a NEW interaction from a natural-language note. Use this the first time
        the rep describes a meeting. Extracts hcp_name, date, time, sentiment, topics,
        materials, samples, attendees, outcomes, follow_ups and fills the form.
        Pass the rep's full original sentence as `note`."""
        patch = _extract_fields(note)
        if not patch:
            return "Could not extract structured fields. Ask the rep to rephrase."
        store.update_draft(session_id, patch)
        filled = ", ".join(f"{k}={v!r}" for k, v in patch.items())
        return f"Form populated. Fields set: {filled}"

    @tool
    def edit_interaction(correction: str) -> str:
        """Edit ONLY specific fields on the current draft. Use when the rep says things
        like 'actually the name was X' or 'change sentiment to negative'. Pass the rep's
        correction sentence verbatim. Only the mentioned fields are updated; the rest
        stay as they are."""
        current = store.get_draft(session_id)
        prompt = (
            f"Current draft JSON: {json.dumps(current)}\n"
            f"Correction from rep: {correction}\n"
            "Return JSON with ONLY the fields that should change. Same key set as the "
            "extraction schema. If a field is unchanged, do NOT include it."
        )
        msg = [
            {"role": "system", "content": _EXTRACT_SYS.format(today=date.today().isoformat())},
            {"role": "user", "content": prompt},
        ]
        raw = _llm().invoke(msg).content.strip()
        patch = _parse_json_response(raw)
        if not patch:
            return "Could not parse correction. Try again with a clearer instruction."
        store.update_draft(session_id, patch)
        return f"Updated fields: {list(patch.keys())}"

    @tool
    def search_hcp(query: str) -> str:
        """Search the HCP directory by partial name. Use when the rep mentions a name
        that may be ambiguous or to verify spelling before logging. Returns up to 5
        matches as JSON."""
        with SessionLocal() as db:
            q = f"%{query}%"
            rows = db.query(HCP).filter(HCP.name.ilike(q)).limit(5).all()
            data = [{"name": r.name, "specialty": r.specialty, "city": r.city} for r in rows]
            return json.dumps(data) if data else "No matches."

    @tool
    def suggest_followups(reason: str = "user requested") -> str:
        """Generate three concrete follow-up actions based on the current draft.
        Use when the rep asks 'what next', or proactively after submitting. Result
        is shown in the 'AI Suggested Follow-ups' panel of the UI. Pass a short
        `reason` describing why follow-ups are being generated (e.g. 'rep asked'
        or 'after submit')."""
        current = store.get_draft(session_id)
        if not current:
            return "Draft is empty; log the interaction first."
        prompt = (
            f"Given this HCP interaction draft, propose exactly 3 concise follow-up "
            f"actions (one per line, no numbering, max 15 words each, action verbs first). "
            f"Draft: {json.dumps(current)}"
        )
        raw = _llm().invoke([{"role": "user", "content": prompt}]).content.strip()
        items = [ln.strip("-• ").strip() for ln in raw.splitlines() if ln.strip()][:3]
        store.set_suggestions(session_id, items)
        return "Suggested follow-ups: " + " | ".join(items)

    @tool
    def submit_interaction(confirm: str = "yes") -> str:
        """Persist the current draft to the database. Use when the rep says 'log it',
        'save', 'submit', or sends the literal text 'submit this interaction'.
        Pass `confirm='yes'` to proceed. Returns the saved row id."""
        current = store.get_draft(session_id)
        if not current.get("hcp_name"):
            return "Cannot submit: hcp_name is missing. Ask the rep for the HCP name."
        with SessionLocal() as db:
            row = Interaction(
                hcp_name=current.get("hcp_name"),
                interaction_type=current.get("interaction_type"),
                date=current.get("date"),
                time=current.get("time"),
                attendees=current.get("attendees") or [],
                topics=current.get("topics"),
                materials=current.get("materials") or [],
                samples=current.get("samples") or [],
                sentiment=current.get("sentiment"),
                outcomes=current.get("outcomes"),
                follow_ups=current.get("follow_ups") or [],
            )
            db.add(row)
            db.commit()
            db.refresh(row)
            store.set_saved_id(session_id, row.id)
            return f"Saved interaction id={row.id}."

    return [log_interaction, edit_interaction, search_hcp, suggest_followups, submit_interaction]
