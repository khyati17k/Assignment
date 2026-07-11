from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class InteractionBase(BaseModel):
    hcp_id: int
    channel: str = "In-person"
    interaction_date: Optional[datetime] = None
    products_discussed: list[str] = Field(default_factory=list)
    discussion_topics: list[str] = Field(default_factory=list)
    samples_dropped: list[str] = Field(default_factory=list)
    outcome: str = "Logged"
    sentiment: str = "Neutral"
    next_step: str = ""
    follow_up_date: str = ""
    raw_notes: str = ""
    ai_summary: str = ""
    compliance_flags: list[str] = Field(default_factory=list)
    extracted_entities: dict = Field(default_factory=dict)


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    hcp_id: Optional[int] = None
    channel: Optional[str] = None
    interaction_date: Optional[datetime] = None
    products_discussed: Optional[list[str]] = None
    discussion_topics: Optional[list[str]] = None
    samples_dropped: Optional[list[str]] = None
    outcome: Optional[str] = None
    sentiment: Optional[str] = None
    next_step: Optional[str] = None
    follow_up_date: Optional[str] = None
    raw_notes: Optional[str] = None
    ai_summary: Optional[str] = None
    compliance_flags: Optional[list[str]] = None
    extracted_entities: Optional[dict] = None


class InteractionRead(InteractionBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AgentChatRequest(BaseModel):
    message: str
    selected_hcp_id: Optional[int] = None
    interaction_id: Optional[int] = None


class AgentChatResponse(BaseModel):
    reply: str
    action: str
    draft: Optional[dict] = None
    interaction: Optional[InteractionRead] = None
    compliance_flags: list[str] = Field(default_factory=list)
    recommendations: list[str] = Field(default_factory=list)
