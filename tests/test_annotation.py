"""Tests for annotation records."""

import pytest

from ehsmd.annotation import AnnotationError, validate_record


def _payload(**overrides: str) -> dict[str, str]:
    record = {
        "text_id": "t1",
        "text": "ሰላም",
        "language": "am",
        "sentiment": "neutral",
        "hate_speech": "none",
        "hate_target": "none",
        "misinformation": "no_claim",
        "annotator_id": "ann01",
        "source_id": "src01",
        "notes": "",
    }
    record.update(overrides)
    return record


def test_accepts_a_complete_record() -> None:
    record = validate_record(_payload())
    assert record.language == "am"
    assert record.sentiment == "neutral"


def test_requires_a_target_when_hate_is_present() -> None:
    with pytest.raises(AnnotationError, match="hate_target"):
        validate_record(_payload(hate_speech="hate", hate_target="none"))
    record = validate_record(
        _payload(hate_speech="offensive", hate_target="politics", sentiment="negative")
    )
    assert record.hate_target == "politics"


def test_requires_notes_for_claim_labels() -> None:
    with pytest.raises(AnnotationError, match="notes"):
        validate_record(_payload(misinformation="misleading"))
    record = validate_record(
        _payload(misinformation="unverified", notes="Claim identified; no source recorded.")
    )
    assert record.misinformation == "unverified"


def test_rejects_contact_details_in_the_annotator_id() -> None:
    with pytest.raises(AnnotationError, match="annotator_id"):
        validate_record(_payload(annotator_id="annotator@example.com"))


def test_rejects_unknown_fields() -> None:
    payload = _payload()
    payload["model_score"] = "0.99"
    with pytest.raises(AnnotationError):
        validate_record(payload)
