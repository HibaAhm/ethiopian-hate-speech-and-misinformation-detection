"""Command line for the three collectors.

Examples, from the repository root:

    python -m ehsmd.collection telegram --dry-run
    python -m ehsmd.collection news --dry-run
    python -m ehsmd.collection social --dry-run
"""

from __future__ import annotations

import argparse
import json
import os
import sys


def main(argv: list[str] | None = None) -> int:
    """Run one collector. Returns 0 for a completed run and 2 for a refusal."""
    parser = argparse.ArgumentParser(
        prog="python -m ehsmd.collection",
        description="Collect permitted public Amharic, Afaan Oromoo, and code-switched text.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    for name, help_text in (
        ("telegram", "Collect public Telegram broadcast channels with Telethon."),
        ("news", "Collect permitted news pages with BeautifulSoup."),
        ("social", "Collect public comments through a registered official API."),
    ):
        command = subparsers.add_parser(name, help=help_text)
        command.add_argument(
            "--dry-run",
            action="store_true",
            help="Validate the configuration and write no raw files. Does not contact the source.",
        )
        command.add_argument(
            "--max-pages",
            type=int,
            default=None,
            help="Override the page cap for this run.",
        )
        if name == "telegram":
            command.add_argument(
                "--login",
                action="store_true",
                help="Authorize the Telethon session and do not collect messages.",
            )
    args = parser.parse_args(argv)
    _load_local_env()
    if args.command == "telegram" and args.login:
        if args.dry_run:
            print(
                json.dumps({"ok": False, "error": "Choose either --login or --dry-run."}, ensure_ascii=False),
                file=sys.stderr,
            )
            return 2
        return _login()
    try:
        stats = _run(args.command, dry_run=args.dry_run, max_pages=args.max_pages)
    except Exception as exc:
        if isinstance(exc, (KeyboardInterrupt, SystemExit)):
            raise
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps({"ok": True, **stats.to_dict()}, ensure_ascii=False, indent=2))
    return 0


def _run(command: str, *, dry_run: bool, max_pages: int | None):
    from ehsmd.collection.news import collect_news
    from ehsmd.collection.settings import load_collection_settings
    from ehsmd.collection.social import collect_social
    from ehsmd.collection.telegram_collect import collect_telegram

    settings = load_collection_settings()
    if command == "telegram":
        return collect_telegram(settings, dry_run=dry_run, max_pages=max_pages)
    if command == "news":
        return collect_news(settings, dry_run=dry_run, max_pages=max_pages)
    if command == "social":
        return collect_social(settings, dry_run=dry_run, max_pages=max_pages)
    raise ValueError(f"Unknown collector: {command}")


def _login() -> int:
    """Start Telethon's own login flow. No messages are requested."""
    from ehsmd.collection.settings import load_collection_settings
    from ehsmd.collection.telethon_client import authorize_session

    settings = load_collection_settings()
    authorize_session(settings)
    print(
        json.dumps(
            {"ok": True, "note": "Telegram session authorized. No messages were collected."},
            ensure_ascii=False,
        )
    )
    return 0


def _load_local_env() -> None:
    """Load ``.env`` without overriding variables already set in the process.

    Values are not printed.
    """
    from ehsmd.config import project_root

    path = project_root() / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

