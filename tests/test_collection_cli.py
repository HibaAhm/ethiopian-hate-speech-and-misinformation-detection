"""Command tests. They use the repository configuration and do not collect posts."""

import json

from ehsmd.collection.cli import main


def test_dry_run_commands_refuse_empty_sources(capsys) -> None:
    for command in ("telegram", "news", "social"):
        assert main([command, "--dry-run"]) == 2
        error = json.loads(capsys.readouterr().err)
        assert error["ok"] is False
        assert error["error"]
        assert "TELEGRAM_API_HASH" not in error["error"]


def test_login_and_dry_run_cannot_be_combined(capsys) -> None:
    assert main(["telegram", "--login", "--dry-run"]) == 2
    assert "either" in capsys.readouterr().err
