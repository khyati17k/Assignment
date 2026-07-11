from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


class InteractionFormState(BaseModel):
    hcp_name: str = ""
    interaction_type: str = "Meeting"
    date: str = ""
    time: str = ""
    attendees: str = ""
    topics_discussed: str = ""
    materials_shared: list[str] = Field(default_factory=list)
    samples_distributed: list[str] = Field(default_factory=list)
    sentiment: str = "Neutral"
    outcomes: str = ""
    follow_up_actions: str = ""
    ai_suggested_follow_ups: list[str] = Field(default_factory=list)


class ChatMessage(BaseModel):
    role: str
    content: str


class AgentChatRequest(BaseModel):
    message: str
    form_state: Optional[dict[str, Any]] = None
    history: list[ChatMessage] = Field(default_factory=list)


class AgentChatResponse(BaseModel):
    reply: str
    form_state: dict[str, Any]
    last_action: str = ""
    follow_up_suggestion: str = ""
    success: bool = True
