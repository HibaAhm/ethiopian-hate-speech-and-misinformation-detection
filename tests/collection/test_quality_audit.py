"""Quality audit reports counts and omits post text."""

from __future__ import annotations

import json

from collection.quality.audit import audit_repository, render_markdown


def test_audit_counts_records_and_hides_text(tmp_path) -> None:
    telegram = tmp_path / "data" / "raw" / "telegram"
    telegram.mkdir(parents=True)
    secret = "UNIQUE-POST-TEXT-9f3c"
    email = "person@example.test"
    record = {
        "message_id": 1,
        "channel_name": "Public Channel",
        "channel_username": "PublicChannel",
        "text": f"{secret} contact {email} or +251900000000",
        "message_date": "2024-06-01T00:00:00+00:00",
        "message_url": "https://t.me/PublicChannel/1",
        "collection_date": "2024-06-02T00:00:00+00:00",
        "language": "am",
        "author": "should-not-be-stored",
    }
    (telegram / "publicchannel.jsonl").write_text(json.dumps(record) + "\n" + json.dumps(record) + "\n", encoding="utf-8")
    registry = tmp_path / "data" / "source_registry"
    registry.mkdir()
    (registry / "telegram_sources.csv").write_text(
        "channel_username,language,approval_status,notes\nPublicChannel,am,approved,note\n",
        encoding="utf-8",
    )
    report = audit_repository(tmp_path)
    rendered = render_markdown(report)
    assert secret not in rendered
    assert email not in rendered
    assert "+251900000000" not in rendered
    assert "should-not-be-stored" not in rendered
    files = report["telegram"]
    assert files[0]["records"] == 2
    assert files[0]["duplicate_ids"] == 1
    assert files[0]["email_records"] == 2
    assert files[0]["phone_records"] == 2
    assert files[0]["unexpected_fields"] == ["author"]
    assert report["registries"]["telegram"]["approval_counts"] == {"approved": 1}
