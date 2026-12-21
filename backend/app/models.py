from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Enum, ForeignKey, func
)
from sqlalchemy.orm import relationship
from .database import Base


class Rep(Base):
    __tablename__ = "reps"
    rep_id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(150), nullable=False, unique=True)
    territory = Column(String(120))
    created_at = Column(DateTime, server_default=func.now())

    interactions = relationship("Interaction", back_populates="rep")


class HCP(Base):
    __tablename__ = "hcps"
    hcp_id = Column(Integer, primary_key=True, autoincrement=True)
    full_name = Column(String(150), nullable=False)
    specialty = Column(String(120))
    institution = Column(String(200))
    email = Column(String(150))
    phone = Column(String(30))
    tier = Column(Enum("A", "B", "C"), default="B")
    created_at = Column(DateTime, server_default=func.now())

    interactions = relationship("Interaction", back_populates="hcp")


class Material(Base):
    __tablename__ = "materials"
    material_id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False)
    material_type = Column(
        Enum("Brochure", "Clinical Study", "Detail Aid", "Video", "Other"),
        default="Brochure",
    )
    product_name = Column(String(150))
    active = Column(Boolean, default=True)


class Sample(Base):
    __tablename__ = "samples"
    sample_id = Column(Integer, primary_key=True, autoincrement=True)
    product_name = Column(String(150), nullable=False)
    lot_number = Column(String(60))
    units_in_stock = Column(Integer, default=0)


class Interaction(Base):
    __tablename__ = "interactions"
    interaction_id = Column(Integer, primary_key=True, autoincrement=True)
    hcp_id = Column(Integer, ForeignKey("hcps.hcp_id", ondelete="CASCADE"), nullable=False)
    rep_id = Column(Integer, ForeignKey("reps.rep_id", ondelete="CASCADE"), nullable=False)
    interaction_type = Column(
        Enum("Meeting", "Call", "Email", "Conference", "Virtual"), default="Meeting"
    )
    interaction_datetime = Column(DateTime, nullable=False)
    attendees = Column(Text)
    topics_discussed = Column(Text)
    sentiment = Column(Enum("Positive", "Neutral", "Negative"), default="Neutral")
    outcomes = Column(Text)
    follow_up_actions = Column(Text)
    source = Column(Enum("form", "chat"), default="form")
    raw_transcript = Column(Text)
    created_by_agent = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    hcp = relationship("HCP", back_populates="interactions")
    rep = relationship("Rep", back_populates="interactions")
    suggestions = relationship("FollowUpSuggestion", back_populates="interaction")


class FollowUpSuggestion(Base):
    __tablename__ = "follow_up_suggestions"
    suggestion_id = Column(Integer, primary_key=True, autoincrement=True)
    interaction_id = Column(
        Integer, ForeignKey("interactions.interaction_id", ondelete="CASCADE"), nullable=False
    )
    suggestion_text = Column(String(500), nullable=False)
    accepted = Column(Boolean, default=False)
    created_at = Column(DateTime, server_default=func.now())

    interaction = relationship("Interaction", back_populates="suggestions")


class AgentConversation(Base):
    __tablename__ = "agent_conversations"
    conversation_id = Column(Integer, primary_key=True, autoincrement=True)
    rep_id = Column(Integer, ForeignKey("reps.rep_id", ondelete="CASCADE"), nullable=False)
    interaction_id = Column(
        Integer, ForeignKey("interactions.interaction_id", ondelete="SET NULL"), nullable=True
    )
    role = Column(Enum("user", "assistant", "tool"), nullable=False)
    content = Column(Text)
    tool_name = Column(String(100))
    created_at = Column(DateTime, server_default=func.now())
