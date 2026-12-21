from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from langchain_core.messages import HumanMessage

from ..database import get_db
from ..schemas import ChatRequest, ChatResponse
from ..agent.graph import hcp_agent

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
def chat_with_agent(payload: ChatRequest, db: Session = Depends(get_db)):
    """Conversational entry point for the 'AI Assistant' panel. Streams the
    rep's message through the LangGraph agent, which decides which of the
    5 tools (if any) to invoke, then returns a natural-language reply."""

    db.execute(
        text(
            "INSERT INTO agent_conversations (rep_id, interaction_id, role, content) "
            "VALUES (:rep_id, :interaction_id, 'user', :content)"
        ),
        {"rep_id": payload.rep_id, "interaction_id": payload.interaction_id, "content": payload.message},
    )
    db.commit()

    result = hcp_agent.invoke({"messages": [HumanMessage(content=payload.message)]})
    final_message = result["messages"][-1]

    tool_calls_used = [
        m.name for m in result["messages"] if getattr(m, "type", "") == "tool"
    ]

    db.execute(
        text(
            "INSERT INTO agent_conversations (rep_id, interaction_id, role, content) "
            "VALUES (:rep_id, :interaction_id, 'assistant', :content)"
        ),
        {
            "rep_id": payload.rep_id,
            "interaction_id": payload.interaction_id,
            "content": final_message.content,
        },
    )
    db.commit()

    return ChatResponse(
        reply=final_message.content,
        interaction_id=payload.interaction_id,
        tool_calls=tool_calls_used,
    )
