"""Registries added for the Phase 1 gap pass. No network and no raw-file writes."""

from __future__ import annotations

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data" / "source_registry"


def _rows(name: str) -> list[dict[str, str]]:
    with (REGISTRY / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_approval_record_does_not_invent_a_reviewer() -> None:
    rows = {row["username"]: row for row in _rows("source_approval_records.csv")}
    for username in ("fanatelevision", "afanoromofana"):
        row = rows[username]
        assert row["reviewer_name"] == "Hiba"
        assert row["approval_date"] == "2026-12-02"
        assert row["permission_terms_review"] == "not_documented"
        assert row["approval_decision"] == "needs_human_documentation"
    for username in ("tikvahethiopia", "ebcnewsnow", "tikvahethafaanoromoo", "OBN_VoiceOfthepeople"):
        row = rows[username]
        assert row["reviewer_name"] == ""
        assert row["approval_date"] == ""
        assert row["approval_decision"] == "pending_in_telegram_registry"
    telegram = {row["channel_username"]: row["approval_status"] for row in _rows("telegram_sources.csv")}
    assert telegram["fanatelevision"] == "approved"
    assert telegram["afanoromofana"] == "approved"
    assert telegram["tikvahethiopia"] == "pending"


def test_language_review_matches_jsonl_and_leaves_text_untouched() -> None:
    review = _rows("telegram_language_review.csv")
    assert len(review) == 40
    assert all(row["reviewer"] == "Hiba" for row in review)
    assert all("Human language review was completed on 2026-12-02." in row["notes"] for row in review)
    assert all("No human review has been done" not in row["notes"] for row in review)
    by_id = {row["record_id"]: row for row in review}
    unknown = by_id["fanatelevision:113530"]
    assert unknown["human_verified_language"] == "unknown"
    assert unknown["review_status"] == "needs_manual_review"
    assert "only a URL" in unknown["notes"]
    short = by_id["fanatelevision:113532"]
    assert short["human_verified_language"] == "am"
    assert short["review_status"] == "reviewed"
    found: set[str] = set()
    for channel in ("fanatelevision", "afanoromofana"):
        path = ROOT / "data" / "raw" / "telegram" / f"{channel}.jsonl"
        before = path.read_bytes()
        for line in before.decode("utf-8").splitlines():
            if line.strip():
                item = json.loads(line)
                found.add(f"{channel}:{item['message_id']}")
                assert "text" not in review[0]
        assert path.read_bytes() == before
    assert {row["record_id"] for row in review} == found
    amharic = [row for row in review if row["channel_username"] == "fanatelevision" and row["message_id"] != "113530"]
    assert len(amharic) == 19
    assert all(row["human_verified_language"] == "am" and row["review_status"] == "reviewed" for row in amharic)
    oromo = [row for row in review if row["channel_username"] == "afanoromofana"]
    assert len(oromo) == 20
    assert all(row["human_verified_language"] == "om" and row["review_status"] == "reviewed" for row in oromo)
    assert all(row["original_language_estimate"] == "latin_script_not_a_language_label" for row in oromo)
    assert all("human-reviewed from the message text" in row["notes"] for row in review)


def test_investigated_datasets_and_claims_are_not_local_labels() -> None:
    datasets = _rows("investigated_datasets.csv")
    assert datasets
    assert {row["local_status"] for row in datasets} == {"not_downloaded"}
    claims = _rows("misinformation_claim_candidates.csv")
    assert claims
    assert all(row["project_claim_label"] == "" for row in claims)
    assert all(row["label_status"] == "pending_supervisor_approval" for row in claims)
    news = _rows("news_sources.csv")
    assert {row["approval_status"] for row in news} == {"pending"}
    assert {row["permission_status"] for row in news} == {"not_reviewed"}
