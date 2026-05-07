from pydantic import BaseModel, Field
from typing import Optional


class ChatIn(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=64)
    message: str = Field(..., min_length=1, max_length=2000)


class Draft(BaseModel):
    hcp_name: Optional[str] = None
    interaction_type: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    attendees: list[str] = []
    topics: Optional[str] = None
    materials: list[str] = []
    samples: list[str] = []
    sentiment: Optional[str] = None
    outcomes: Optional[str] = None
    follow_ups: list[str] = []


class ChatOut(BaseModel):
    reply: str
    draft: Draft
    suggestions: list[str] = []
    saved_id: Optional[int] = None
