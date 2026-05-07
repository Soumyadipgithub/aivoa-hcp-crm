from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import datetime
from .db import Base


class HCP(Base):
    __tablename__ = "hcps"
    id = Column(Integer, primary_key=True)
    name = Column(String(120), nullable=False, index=True)
    specialty = Column(String(80))
    city = Column(String(80))


class Interaction(Base):
    __tablename__ = "interactions"
    id = Column(Integer, primary_key=True)
    hcp_name = Column(String(120))
    interaction_type = Column(String(40))
    date = Column(String(20))
    time = Column(String(20))
    attendees = Column(ARRAY(String), default=list)
    topics = Column(Text)
    materials = Column(ARRAY(String), default=list)
    samples = Column(ARRAY(String), default=list)
    sentiment = Column(String(20))
    outcomes = Column(Text)
    follow_ups = Column(ARRAY(String), default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
