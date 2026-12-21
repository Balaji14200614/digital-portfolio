from datetime import datetime
from pydantic import BaseModel, ConfigDict


class InteractionCreate(BaseModel):
    hcp_id: int
    rep_id: int
    interaction_type: str = "Meeting"
    interaction_datetime: datetime
    attendees: str | None = None
    topics_discussed: str | None = None
    sentiment: str = "Neutral"
    outcomes: str | None = None
    follow_up_actions: str | None = None
    material_ids: list[int] = []
    sample_ids: list[int] = []


class InteractionUpdate(BaseModel):
    interaction_type: str | None = None
    interaction_datetime: datetime | None = None
    attendees: str | None = None
    topics_discussed: str | None = None
    sentiment: str | None = None
    outcomes: str | None = None
    follow_up_actions: str | None = None


class InteractionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    interaction_id: int
    hcp_id: int
    rep_id: int
    interaction_type: str
    interaction_datetime: datetime
    attendees: str | None
    topics_discussed: str | None
    sentiment: str
    outcomes: str | None
    follow_up_actions: str | None
    source: str
    created_by_agent: bool


class ChatRequest(BaseModel):
    rep_id: int
    message: str
    # Optional: if the rep is already mid-conversation about a specific interaction
    interaction_id: int | None = None


class ChatResponse(BaseModel):
    reply: str
    interaction_id: int | None = None
    tool_calls: list[str] = []
    suggestions: list[str] = []
