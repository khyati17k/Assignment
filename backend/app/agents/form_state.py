from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any


def empty_form_state() -> dict[str, Any]:
    return {
        "hcp_name": "",
        "interaction_type": "Meeting",
        "date": "",
        "time": "",
        "attendees": "",
        "topics_discussed": "",
        "materials_shared": [],
        "samples_distributed": [],
        "sentiment": "Neutral",
        "outcomes": "",
        "follow_up_actions": "",
        "ai_suggested_follow_ups": [],
    }


def merge_form_state(current: dict[str, Any] | None, updates: dict[str, Any]) -> dict[str, Any]:
    merged = deepcopy(current or empty_form_state())
    for key, value in updates.items():
        if value is None:
            continue
        if isinstance(value, str) and value.strip() == "":
            continue
        if isinstance(value, list) and not value:
            continue
        merged[key] = value
    return merged


def form_state_context() -> str:
    today = datetime.now().strftime("%m/%d/%Y")
    return (
        f"Today's date is {today}. "
        "When the user says 'today', use this date in MM/DD/YYYY format. "
        "Default interaction_type is Meeting unless specified otherwise. "
        "Sentiment must be one of: Positive, Neutral, Negative."
    )
