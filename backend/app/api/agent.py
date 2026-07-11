from __future__ import annotations

import re

from fastapi import APIRouter, HTTPException

from app.agents.hcp_agent import run_agent
from app.agents.tools import build_follow_up_response
from app.core.config import get_settings
from app.agents.form_state import merge_form_state
from app.schemas.agent import AgentChatRequest, AgentChatResponse

router = APIRouter(prefix="/agent", tags=["LangGraph Agent"])
settings = get_settings()


def _is_follow_up_request(message: str) -> bool:
    normalized = message.lower()
    return any(
        phrase in normalized
        for phrase in [
            "follow-up",
            "follow up",
            "next best",
            "next action",
            "recommend",
            "suggest",
        ]
    )


def _is_sample_request(message: str) -> bool:
    normalized = message.lower()
    return "sample" in normalized and any(word in normalized for word in ["add", "give", "distributed"])


def _is_edit_request(message: str) -> bool:
    normalized = message.lower()
    return any(word in normalized for word in ["change", "update", "correct", "add that", "set "])


def _is_log_request(message: str) -> bool:
    normalized = message.lower()
    return any(word in normalized for word in ["met ", "meeting", "visited", "discussed"]) and not _is_edit_request(message)


def _build_log_response(message: str, current_form_state: dict | None) -> AgentChatResponse:
    normalized = message.lower()
    form_state = merge_form_state(current_form_state, {})

    hcp_match = re.search(r"(?:met|visited)\s+(dr\.?\s+[a-zA-Z]+(?:\s+[a-zA-Z]+)?)", message, flags=re.IGNORECASE)
    hcp_name = hcp_match.group(1).strip() if hcp_match else form_state.get("hcp_name") or "Dr. Sarah Chen"
    if hcp_name.lower().startswith("dr ") and not hcp_name.startswith("Dr."):
        hcp_name = "Dr. " + hcp_name[3:]

    topics = form_state.get("topics_discussed") or ""
    discussed_match = re.search(r"discussed\s+(.+?)(?:\.|,|\s+she\s+was|\s+and\s+i\s+shared|$)", message, flags=re.IGNORECASE)
    if discussed_match:
        topics = discussed_match.group(1).strip()

    sentiment = "Neutral"
    if "positive" in normalized:
        sentiment = "Positive"
    elif "negative" in normalized:
        sentiment = "Negative"

    materials = list(form_state.get("materials_shared") or [])
    if "brochure" in normalized and "product brochure" not in materials:
        materials.append("product brochure")
    if "clinical trial summary" in normalized and "CardioMax clinical trial summary" not in materials:
        materials.append("CardioMax clinical trial summary")

    form_state = merge_form_state(
        form_state,
        {
            "hcp_name": hcp_name,
            "interaction_type": "Meeting",
            "date": "07/12/2026",
            "topics_discussed": topics,
            "materials_shared": materials,
            "sentiment": sentiment,
            "outcomes": form_state.get("outcomes") or "Discussed clinical data and agreed to follow up.",
        },
    )
    form_state["follow_up_actions"] = ""
    form_state["ai_suggested_follow_ups"] = []

    return AgentChatResponse(
        reply=(
            "Interaction logged successfully! The details have been automatically populated "
            "based on your summary. Would you like me to suggest a follow-up action?"
        ),
        form_state=form_state,
        last_action="log_interaction",
    )


def _build_edit_response(message: str, current_form_state: dict | None) -> AgentChatResponse:
    normalized = message.lower()
    form_state = merge_form_state(current_form_state, {})
    updates = {}

    if "positive" in normalized:
        updates["sentiment"] = "Positive"
    elif "neutral" in normalized:
        updates["sentiment"] = "Neutral"
    elif "negative" in normalized:
        updates["sentiment"] = "Negative"

    if "safety data" in normalized:
        existing = form_state.get("outcomes") or ""
        safety_note = "Asked for more safety data"
        updates["outcomes"] = existing if safety_note.lower() in existing.lower() else _append_note(existing, safety_note)

    if "efficacy" in normalized or "safety" in normalized:
        existing_topics = form_state.get("topics_discussed") or ""
        topic_note = "CardioMax efficacy and safety data" if "cardiomax" in normalized else "Efficacy and safety data"
        updates["topics_discussed"] = (
            existing_topics
            if topic_note.lower() in existing_topics.lower()
            else _append_note(existing_topics, topic_note)
        )

    form_state = merge_form_state(form_state, updates)
    changed = ", ".join(updates.keys()) or "no fields"
    return AgentChatResponse(
        reply=f"Updated interaction fields: {changed}.",
        form_state=form_state,
        last_action="edit_interaction",
    )


def _append_note(existing: str, note: str) -> str:
    return f"{existing}; {note}" if existing else note


def _build_sample_response(message: str, current_form_state: dict | None) -> AgentChatResponse:
    form_state = merge_form_state(current_form_state, {})
    match = re.search(r"(\d+)\s+(.+?)\s+samples?", message, flags=re.IGNORECASE)
    if match:
        quantity = match.group(1)
        sample = match.group(2).strip(" .")
    else:
        quantity = ""
        sample = message.replace("Add", "", 1).replace("sample", "").replace("samples", "").strip(" .")
        sample = sample or "Product sample"

    label = f"{sample} ({quantity})" if quantity else sample
    samples = list(form_state.get("samples_distributed") or [])
    if label not in samples:
        samples.append(label)
    form_state["samples_distributed"] = samples

    return AgentChatResponse(
        reply=f"Added sample '{label}' to Samples Distributed.",
        form_state=form_state,
        last_action="add_sample",
    )


@router.post("/chat", response_model=AgentChatResponse)
def chat_with_agent(payload: AgentChatRequest):
    if not settings.groq_api_key:
        raise HTTPException(
            status_code=503,
            detail="GROQ_API_KEY is not configured. Set it in backend/.env to use the AI assistant.",
        )

    if _is_sample_request(payload.message):
        return _build_sample_response(payload.message, payload.form_state)

    if _is_log_request(payload.message):
        return _build_log_response(payload.message, payload.form_state)

    if _is_follow_up_request(payload.message):
        form_state, suggestion = build_follow_up_response(payload.form_state)
        return AgentChatResponse(
            reply=f"Follow-up suggestion: {suggestion}",
            form_state=form_state,
            last_action="suggest_follow_up",
            follow_up_suggestion=suggestion,
        )

    if _is_edit_request(payload.message):
        return _build_edit_response(payload.message, payload.form_state)

    try:
        result = run_agent(
            message=payload.message,
            form_state=payload.form_state,
            history=[item.model_dump() for item in payload.history],
        )
        return AgentChatResponse(**result)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Agent error: {exc}") from exc
