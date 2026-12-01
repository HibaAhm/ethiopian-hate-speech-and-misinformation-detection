"""Validate one human annotation against the configured label schema."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from ehsmd.config import load_labels


class AnnotationError(ValueError):
    """Raised when a record does not match the annotation schema."""


class AnnotationRecord(BaseModel):
    """One human-labeled post.

    ``source_id`` is an opaque internal id. Do not put usernames, phone
    numbers, or profile URLs in any field. ``annotator_id`` is a short code
    assigned by the group, not a contact address.
    """

    model_config = ConfigDict(extra="forbid")

    text_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    language: str
    sentiment: str
    hate_speech: str
    hate_target: str
    misinformation: str
    annotator_id: str = Field(min_length=1)
    source_id: str = Field(min_length=1)
    notes: str = ""


def validate_record(payload: dict[str, Any], schema: dict[str, Any] | None = None) -> AnnotationRecord:
    """Return a validated record or raise ``AnnotationError``.

    Sentiment, hate speech, and misinformation are checked separately. A claim
    label listed in ``claim_labels_requiring_notes`` must include a note so a
    screening decision is not stored without a written reason.
    """
    schema = schema or load_labels()
    try:
        record = AnnotationRecord.model_validate(payload)
    except Exception as exc:
        raise AnnotationError(str(exc)) from exc

    errors: list[str] = []
    _require_member(record.language, schema["languages"], "language", errors)
    _require_member(record.sentiment, schema["sentiment"], "sentiment", errors)
    _require_member(record.hate_speech, schema["hate_speech"], "hate_speech", errors)
    _require_member(record.hate_target, schema["hate_targets"], "hate_target", errors)
    _require_member(record.misinformation, schema["misinformation"], "misinformation", errors)

    constraints = schema["constraints"]
    none_label = constraints["hate_none_label"]
    none_target = constraints["hate_none_target"]
    if record.hate_speech == none_label and record.hate_target != none_target:
        errors.append("hate_target must be none when hate_speech is none")
    if record.hate_speech != none_label and record.hate_target == none_target:
        errors.append("hate_target is required when hate_speech is offensive or hate")

    if record.misinformation in constraints["claim_labels_requiring_notes"] and not record.notes.strip():
        errors.append("notes are required for claim-level misinformation labels")

    if "@" in record.annotator_id or record.annotator_id.lower().startswith("http"):
        errors.append("annotator_id must be an opaque code, not contact information")

    if errors:
        raise AnnotationError("; ".join(errors))
    return record


def _require_member(value: str, allowed: list[str], field_name: str, errors: list[str]) -> None:
    if value not in allowed:
        errors.append(f"{field_name} must be one of: {', '.join(allowed)}")
