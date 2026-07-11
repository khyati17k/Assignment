from __future__ import annotations

import json
from typing import Annotated, Any, Optional

from langchain_core.messages import ToolMessage
from langchain_core.tools import InjectedToolCallId, tool
from langgraph.prebuilt import InjectedState
from langgraph.types import Command

from app.agents.form_state import merge_form_state


def normalize_list_value(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(item) for item in value if str(item).strip()]
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped or stripped.lower() == "null":
            return []
        if stripped.startswith("["):
            try:
                parsed = json.loads(stripped)
            except json.JSONDecodeError:
                return [stripped]
            if isinstance(parsed, list):
                return [str(item) for item in parsed if str(item).strip()]
            if parsed is None:
                return []
        return [stripped]
    return [str(value)]


def build_follow_up_response(current_form_state: dict | None, reason: str = "") -> tuple[dict, str]:
    form = merge_form_state(current_form_state, {})
    hcp = form.get("hcp_name") or "the HCP"
    sentiment = form.get("sentiment") or "Neutral"
    materials = form.get("materials_shared") or []
    material_name = materials[0] if materials else "approved product material"

    if sentiment == "Positive":
        suggestions = [
            f"Schedule a follow-up meeting with {hcp} within 2 weeks",
            f"Send {material_name} after the visit",
            f"Consider {hcp} for an advisory board invite list",
        ]
    elif sentiment == "Negative":
        suggestions = [
            f"Arrange a medical liaison call with {hcp} to address concerns",
            "Send approved safety data before the next visit",
            "Schedule a shorter check-in after the medical liaison follow-up",
        ]
    else:
        suggestions = [
            f"Send approved product materials to {hcp}",
            "Confirm clinical interest at the next touchpoint",
            "Schedule a routine follow-up in 2 weeks",
        ]

    if reason:
        suggestions.append(f"Context note: {reason}")

    form["follow_up_actions"] = "\n".join(f"- {item}" for item in suggestions)
    form["ai_suggested_follow_ups"] = suggestions
    return form, "; ".join(suggestions)


def _tool_command(
    tool_call_id: str,
    form_state: dict,
    message: str,
    *,
    last_action: str,
    follow_up_suggestion: str = "",
) -> Command:
    update: dict = {
        "form_state": form_state,
        "last_action": last_action,
        "messages": [ToolMessage(content=message, tool_call_id=tool_call_id)],
    }
    if follow_up_suggestion:
        update["follow_up_suggestion"] = follow_up_suggestion
    return Command(update=update)


@tool
def log_interaction(
    hcp_name: str,
    topics_discussed: str = "",
    sentiment: str = "Neutral",
    interaction_type: str = "Meeting",
    date: str = "",
    time: str = "",
    attendees: str = "",
    materials_shared: Optional[Any] = None,
    samples_distributed: Optional[Any] = None,
    outcomes: str = "",
    state: Annotated[dict, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command:
    """Log a new HCP interaction by populating the interaction form from extracted details.

    Use when the user describes a visit or meeting for the first time.
    """
    updates = {
        "hcp_name": hcp_name,
        "interaction_type": interaction_type,
        "date": date,
        "time": time,
        "attendees": attendees,
        "topics_discussed": topics_discussed,
        "materials_shared": normalize_list_value(materials_shared),
        "samples_distributed": normalize_list_value(samples_distributed),
        "sentiment": sentiment,
        "outcomes": outcomes,
    }
    form_state = merge_form_state(state.get("form_state"), updates)
    form_state["follow_up_actions"] = ""
    form_state["ai_suggested_follow_ups"] = []
    message = (
        f"Interaction logged for {hcp_name}. "
        f"Populated fields: HCP name, date, sentiment ({sentiment}), "
        f"topics, and materials."
    )
    return _tool_command(tool_call_id, form_state, message, last_action="log_interaction")


@tool
def edit_interaction(
    hcp_name: Optional[str] = None,
    interaction_type: Optional[str] = None,
    date: Optional[str] = None,
    time: Optional[str] = None,
    attendees: Optional[str] = None,
    topics_discussed: Optional[str] = None,
    materials_shared: Optional[Any] = None,
    samples_distributed: Optional[Any] = None,
    sentiment: Optional[str] = None,
    outcomes: Optional[str] = None,
    state: Annotated[dict, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command:
    """Edit specific fields on the current interaction form without changing unspecified fields.

    Use when the user corrects or updates previously logged information.
    Only pass fields that need to change.
    """
    normalized_materials = normalize_list_value(materials_shared)
    normalized_samples = normalize_list_value(samples_distributed)
    updates = {
        key: value
        for key, value in {
            "hcp_name": hcp_name,
            "interaction_type": interaction_type,
            "date": date,
            "time": time,
            "attendees": attendees,
            "topics_discussed": topics_discussed,
            "materials_shared": normalized_materials,
            "samples_distributed": normalized_samples,
            "sentiment": sentiment,
            "outcomes": outcomes,
        }.items()
        if value is not None and value != "" and value != []
    }
    form_state = merge_form_state(state.get("form_state"), updates)
    changed = ", ".join(updates.keys()) or "no fields"
    message = f"Updated interaction fields: {changed}."
    return _tool_command(tool_call_id, form_state, message, last_action="edit_interaction")


@tool
def suggest_follow_up(
    reason: str = "",
    state: Annotated[dict, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command:
    """Suggest a follow-up action based on the current interaction context.

    Use after logging an interaction when the user may need a next step,
    or when they ask for follow-up recommendations.
    """
    form, suggestion = build_follow_up_response((state or {}).get("form_state"), reason)
    message = f"Follow-up suggestions: {suggestion}"
    return _tool_command(
        tool_call_id,
        form,
        message,
        last_action="suggest_follow_up",
        follow_up_suggestion=suggestion,
    )


@tool
def add_material(
    material: str,
    state: Annotated[dict, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command:
    """Add a material (brochure, reprint, slide deck, etc.) to Materials Shared on the form."""
    form = merge_form_state((state or {}).get("form_state"), {})
    materials = list(form.get("materials_shared") or [])
    if material not in materials:
        materials.append(material)
    form["materials_shared"] = materials
    message = f"Added '{material}' to Materials Shared."
    return _tool_command(tool_call_id, form, message, last_action="add_material")


@tool
def add_sample(
    sample: str,
    quantity: str = "",
    state: Annotated[dict, InjectedState] = None,
    tool_call_id: Annotated[str, InjectedToolCallId] = "",
) -> Command:
    """Add a product sample to Samples Distributed on the form."""
    form = merge_form_state((state or {}).get("form_state"), {})
    samples = list(form.get("samples_distributed") or [])
    label = f"{sample} ({quantity})" if quantity else sample
    if label not in samples:
        samples.append(label)
    form["samples_distributed"] = samples
    message = f"Added sample '{label}' to Samples Distributed."
    return _tool_command(tool_call_id, form, message, last_action="add_sample")


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    suggest_follow_up,
    add_material,
    add_sample,
]
