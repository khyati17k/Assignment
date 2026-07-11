from __future__ import annotations

from functools import lru_cache
from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph import add_messages
from langgraph.graph.message import MessagesState
from langgraph.prebuilt import create_react_agent

from app.agents.form_state import empty_form_state, form_state_context
from app.agents.tools import ALL_TOOLS
from app.core.config import get_settings

settings = get_settings()

SYSTEM_PROMPT = f"""You are an AI assistant for logging Healthcare Professional (HCP) interactions.

{form_state_context()}

You control a read-only interaction form on the left side of the screen via tools.
The user describes interactions in natural language on the right chat panel.

Rules:
- When the user describes a new visit or meeting, call log_interaction with extracted fields.
- When the user corrects previously logged data, call edit_interaction with ONLY the fields to change.
- When the user mentions sharing brochures, leaflets, or materials, include them in materials_shared or use add_material.
- When the user mentions samples, use add_sample or include in log_interaction.
- After successfully logging, confirm the populated fields and ask whether the user wants a follow-up suggestion.
- Call suggest_follow_up only when the user explicitly asks for a recommendation or next action.
- Never ask the user to fill the form manually.
- Respond concisely and confirm what was populated or updated.

Available interaction types: Meeting, Phone, Video, Email, Conference.
"""


class AgentState(MessagesState):
    form_state: dict
    last_action: str
    follow_up_suggestion: str
    is_last_step: bool


@lru_cache
def get_llm() -> ChatGroq:
    return ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.2,
    )


def build_agent():
    model = get_llm().bind_tools(ALL_TOOLS)
    return create_react_agent(
        model,
        tools=ALL_TOOLS,
        state_schema=AgentState,
        state_modifier=SYSTEM_PROMPT,
    )


hcp_agent = build_agent()


def run_agent(message: str, form_state: dict | None, history: list[dict] | None = None) -> dict:
    messages: list[AnyMessage] = []
    for item in history or []:
        role = item.get("role", "user")
        content = item.get("content", "")
        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            from langchain_core.messages import AIMessage

            messages.append(AIMessage(content=content))
    messages.append(HumanMessage(content=message))

    result = hcp_agent.invoke(
        {
            "messages": messages,
            "form_state": form_state or empty_form_state(),
            "last_action": "",
            "follow_up_suggestion": "",
            "is_last_step": False,
        }
    )

    reply = ""
    for msg in reversed(result.get("messages", [])):
        if hasattr(msg, "content") and msg.type == "ai" and msg.content:
            if not getattr(msg, "tool_calls", None):
                reply = msg.content if isinstance(msg.content, str) else str(msg.content)
                break

    if not reply:
        for msg in reversed(result.get("messages", [])):
            if hasattr(msg, "content") and msg.type == "tool" and msg.content:
                reply = msg.content if isinstance(msg.content, str) else str(msg.content)
                break

    if not reply:
        reply = "Done."

    return {
        "reply": reply,
        "form_state": result.get("form_state") or empty_form_state(),
        "last_action": result.get("last_action", ""),
        "follow_up_suggestion": result.get("follow_up_suggestion", ""),
    }
