"""
LangGraph agent that powers the "AI Assistant" chat panel on the
Log HCP Interaction screen.

Role of the agent:
- Acts as the conversational front-door for logging/editing interactions.
- Decides, turn by turn, whether it needs to call a tool (search the HCP,
  log the interaction, edit a field, pull history, or suggest follow-ups)
  or whether it can just reply in natural language.
- Maintains short-term conversational state via LangGraph's StateGraph so
  multi-turn corrections ("actually make that Positive sentiment") work
  without the rep re-typing everything.
"""

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langchain_core.messages import SystemMessage

from .llm import get_llm
from .tools import ALL_TOOLS

SYSTEM_PROMPT = """You are the AI Assistant embedded in a pharma CRM's
"Log HCP Interaction" screen. You help field representatives log and edit
interactions with Healthcare Professionals (HCPs) conversationally.

Guidelines:
- If the rep mentions an HCP by name and you don't have their hcp_id yet, call search_hcp first.
- When the rep describes a visit/call in free text, call log_interaction to save it.
- When the rep asks to change/correct something already logged, call edit_interaction.
- After logging an interaction, proactively call suggest_follow_ups and share the results.
- Use get_interaction_history when context about past visits would help.
- Always confirm what you did in one short, friendly sentence. Do not invent data you don't have.
"""


class AgentState(TypedDict):
    messages: Annotated[list, add_messages]


def _call_model(state: AgentState):
    llm = get_llm().bind_tools(ALL_TOOLS)
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}


def _should_continue(state: AgentState):
    last_message = state["messages"][-1]
    if getattr(last_message, "tool_calls", None):
        return "tools"
    return END


def build_agent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("agent", _call_model)
    graph.add_node("tools", ToolNode(ALL_TOOLS))
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", _should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")
    return graph.compile()


# Compiled once at import time; reused across requests.
hcp_agent = build_agent_graph()
