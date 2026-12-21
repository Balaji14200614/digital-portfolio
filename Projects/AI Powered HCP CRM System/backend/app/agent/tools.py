"""
Tools available to the LangGraph HCP-interaction agent.

Each tool is a thin wrapper around the SQLAlchemy models so the LLM can
call them with structured arguments. Two tools are mandatory per the
assignment spec: log_interaction and edit_interaction. Three more are
added to round out a realistic sales-agent toolset: search_hcp,
suggest_follow_ups, and get_interaction_history.
"""

import json
from datetime import datetime, UTC
from langchain_core.tools import tool
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models import HCP, Interaction, FollowUpSuggestion
from .llm import get_llm


def _db() -> Session:
    return SessionLocal()


@tool
def search_hcp(name: str) -> str:
    """Search for a Healthcare Professional by (partial) name and return their
    hcp_id, specialty, institution and tier. Use this first if you don't
    already know the hcp_id for the person being discussed."""
    db = _db()
    try:
        matches = db.query(HCP).filter(HCP.full_name.ilike(f"%{name}%")).limit(5).all()
        if not matches:
            return f"No HCP found matching '{name}'."
        return json.dumps([
            {
                "hcp_id": m.hcp_id,
                "full_name": m.full_name,
                "specialty": m.specialty,
                "institution": m.institution,
                "tier": m.tier,
            }
            for m in matches
        ])
    finally:
        db.close()


@tool
def log_interaction(
    hcp_id: int,
    rep_id: int,
    raw_text: str,
    interaction_type: str = "Meeting",
) -> str:
    """Log a new HCP interaction from free-form text (e.g. a voice note or
    chat message like 'Met Dr. Smith, discussed Product X efficacy, positive
    sentiment, shared brochure'). This tool uses the LLM to extract
    structured fields (topics, sentiment, outcomes, follow-ups) from the
    raw text before saving the interaction to the database. Returns the
    new interaction_id."""
    llm = get_llm()
    extraction_prompt = f"""Extract structured CRM fields from this field-rep note.
Return ONLY valid JSON with keys: topics_discussed, sentiment (Positive/Neutral/Negative),
outcomes, follow_up_actions, attendees.
Note: \"\"\"{raw_text}\"\"\""""
    result = llm.invoke(extraction_prompt)
    try:
        extracted = json.loads(result.content)
    except (json.JSONDecodeError, AttributeError):
        extracted = {
            "topics_discussed": raw_text,
            "sentiment": "Neutral",
            "outcomes": None,
            "follow_up_actions": None,
            "attendees": None,
        }

    db = _db()
    try:
        interaction = Interaction(
            hcp_id=hcp_id,
            rep_id=rep_id,
            interaction_type=interaction_type,
            # datetime.utcnow() is deprecated (and slated for removal) as of
            # Python 3.12+; use an explicit UTC-aware clock and strip the
            # tzinfo to keep storing naive UTC datetimes, matching the
            # `DateTime` (non-timezone-aware) column type in models.py.
            interaction_datetime=datetime.now(UTC).replace(tzinfo=None),
            attendees=extracted.get("attendees"),
            topics_discussed=extracted.get("topics_discussed"),
            sentiment=extracted.get("sentiment", "Neutral"),
            outcomes=extracted.get("outcomes"),
            follow_up_actions=extracted.get("follow_up_actions"),
            source="chat",
            raw_transcript=raw_text,
            created_by_agent=True,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        return f"Interaction logged successfully with interaction_id={interaction.interaction_id}."
    finally:
        db.close()


@tool
def edit_interaction(interaction_id: int, field: str, new_value: str) -> str:
    """Edit/modify a previously logged interaction. 'field' must be one of:
    topics_discussed, sentiment, outcomes, follow_up_actions, attendees,
    interaction_type. Use this when a rep wants to correct or update a
    detail (e.g. 'change the sentiment of interaction 12 to Positive')."""
    allowed_fields = {
        "topics_discussed", "sentiment", "outcomes",
        "follow_up_actions", "attendees", "interaction_type",
    }
    if field not in allowed_fields:
        return f"Cannot edit field '{field}'. Allowed fields: {sorted(allowed_fields)}"

    db = _db()
    try:
        interaction = db.query(Interaction).filter(
            Interaction.interaction_id == interaction_id
        ).first()
        if not interaction:
            return f"No interaction found with id={interaction_id}."
        setattr(interaction, field, new_value)
        db.commit()
        return f"Interaction {interaction_id} updated: {field} -> '{new_value}'."
    finally:
        db.close()


@tool
def suggest_follow_ups(interaction_id: int) -> str:
    """Generate 2-4 AI-suggested follow-up actions for a logged interaction
    (e.g. scheduling a next meeting, sending a study, adding the HCP to an
    advisory board) based on the topics discussed and outcomes, and store
    them for the rep to review/accept."""
    db = _db()
    try:
        interaction = db.query(Interaction).filter(
            Interaction.interaction_id == interaction_id
        ).first()
        if not interaction:
            return f"No interaction found with id={interaction_id}."

        llm = get_llm()
        prompt = f"""Based on this HCP interaction, suggest 3 concise, actionable
follow-up steps for a pharma field rep. Return them as a JSON list of strings.
Topics: {interaction.topics_discussed}
Sentiment: {interaction.sentiment}
Outcomes: {interaction.outcomes}"""
        result = llm.invoke(prompt)
        try:
            suggestions = json.loads(result.content)
        except (json.JSONDecodeError, AttributeError):
            suggestions = [line.strip("- ") for line in result.content.split("\n") if line.strip()]

        for s in suggestions:
            db.add(FollowUpSuggestion(interaction_id=interaction_id, suggestion_text=s))
        db.commit()
        return json.dumps(suggestions)
    finally:
        db.close()


@tool
def get_interaction_history(hcp_id: int, limit: int = 5) -> str:
    """Retrieve the most recent interaction history for a given HCP so the
    agent has context on past conversations before logging a new one."""
    db = _db()
    try:
        rows = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp_id)
            .order_by(Interaction.interaction_datetime.desc())
            .limit(limit)
            .all()
        )
        if not rows:
            return "No prior interactions found for this HCP."
        return json.dumps([
            {
                "interaction_id": r.interaction_id,
                "date": r.interaction_datetime.isoformat(),
                "topics": r.topics_discussed,
                "sentiment": r.sentiment,
                "outcomes": r.outcomes,
            }
            for r in rows
        ])
    finally:
        db.close()


ALL_TOOLS = [
    search_hcp,
    log_interaction,
    edit_interaction,
    suggest_follow_ups,
    get_interaction_history,
]
