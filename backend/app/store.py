from collections import defaultdict
from typing import Any

_drafts: dict[str, dict[str, Any]] = defaultdict(dict)
_suggestions: dict[str, list[str]] = defaultdict(list)
_saved_ids: dict[str, int | None] = defaultdict(lambda: None)


def get_draft(session_id: str) -> dict:
    return _drafts[session_id]


def update_draft(session_id: str, patch: dict) -> dict:
    _drafts[session_id].update({k: v for k, v in patch.items() if v is not None})
    return _drafts[session_id]


def reset_turn(session_id: str) -> None:
    _suggestions[session_id] = []
    _saved_ids[session_id] = None


def set_suggestions(session_id: str, items: list[str]) -> None:
    _suggestions[session_id] = items


def get_suggestions(session_id: str) -> list[str]:
    return _suggestions[session_id]


def set_saved_id(session_id: str, id_: int) -> None:
    _saved_ids[session_id] = id_


def get_saved_id(session_id: str) -> int | None:
    return _saved_ids[session_id]
