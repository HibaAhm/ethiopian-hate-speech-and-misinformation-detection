"""Audit local datasets without rewriting them or printing post text.

Reports contain counts, field names, label names, and checksums. They do not
contain message text, article text, email addresses, or phone numbers.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

from ehsmd.config import project_root
from ehsmd.preprocessing.text import detect_script

TELEGRAM_FIELDS = (
    "message_id",
    "channel_name",
    "channel_username",
    "text",
    "message_date",
    "message_url",
    "collection_date",
    "language",
)
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
_URL_RE = re.compile(r"https?://\S+")
_PHONE_RE = re.compile(r"(?:\+\d{8,15}|\b\d{10,15}\b)")
_MENTION_RE = re.compile(r"(?<!\w)@[A-Za-z0-9_]{3,}")


def audit_repository(root: Path | None = None) -> dict[str, object]:
    """Return count-only audit results for local benchmarks, Telegram files, and registries."""
    root = root or project_root()
    return {
        "telegram": _audit_telegram_dir(root, root / "data" / "raw" / "telegram"),
        "benchmarks": _audit_benchmarks(root),
        "processed": _audit_jsonl_dir(root, root / "data" / "processed" / "huggingface"),
        "news": _audit_jsonl_dir(root, root / "data" / "raw" / "news"),
        "registries": {
            "telegram": _audit_registry(root / "data" / "source_registry" / "telegram_sources.csv", "approval_status"),
            "news": _audit_registry(root / "data" / "source_registry" / "news_sources.csv", "approval_status"),
            "social_media": _audit_registry(
                root / "data" / "source_registry" / "social_media_sources.csv", "approval_status"
            ),
            "misinformation": _audit_registry(
                root / "data" / "source_registry" / "misinformation_sources.csv", "approval_status"
            ),
        },
    }


def render_markdown(report: dict[str, object]) -> str:
    """Render a count-only Markdown report. Text fields are not accepted."""
    lines = [
        "# Phase 1 quality audit",
        "",
        "This report was generated from local files. It records counts, field names, and checksum comparisons. It does not quote social media messages or article text.",
        "",
        "## Telegram JSONL",
        "",
    ]
    telegram = report["telegram"]
    assert isinstance(telegram, list)
    if not telegram:
        lines.append("No Telegram JSONL files were found.")
    for item in telegram:
        assert isinstance(item, dict)
        lines.extend(_file_section(item))
    lines.extend(["", "## Benchmark files", ""])
    benchmarks = report["benchmarks"]
    assert isinstance(benchmarks, dict)
    lines.append(f"Registered gold files checked: {benchmarks['registered_files']}.")
    lines.append(f"Checksum matches: {benchmarks['checksum_matches']}.")
    lines.append(f"Checksum mismatches: {benchmarks['checksum_mismatches']}.")
    lines.append(f"Row-count matches: {benchmarks['row_matches']}.")
    lines.append(f"Row-count mismatches: {benchmarks['row_mismatches']}.")
    lines.append("")
    files = benchmarks["files"]
    assert isinstance(files, list)
    for item in files:
        assert isinstance(item, dict)
        lines.append(
            f"- `{item['path']}`: rows {item['rows']}, sha256 match {item['sha256_match']}, "
            f"row match {item['row_match']}, labels {item['labels']}."
        )
    lines.extend(["", "## Derived processed JSONL", ""])
    lines.append("These files are mapped copies. The raw TSV files were not rewritten.")
    lines.append("")
    processed = report["processed"]
    assert isinstance(processed, list)
    if not processed:
        lines.append("No processed JSONL files were found.")
    for item in processed:
        assert isinstance(item, dict)
        lines.append(f"- `{item['path']}`: records {item['records']}.")
    lines.extend(["", "## News JSONL", ""])
    news = report["news"]
    assert isinstance(news, list)
    if not news:
        lines.append("No news JSONL files were found.")
    for item in news:
        assert isinstance(item, dict)
        lines.append(f"- `{item['path']}`: records {item['records']}.")
    lines.extend(["", "## Source registries", ""])
    registries = report["registries"]
    assert isinstance(registries, dict)
    for name, item in registries.items():
        assert isinstance(item, dict)
        lines.append(
            f"- `{name}`: present {item['present']}, data rows {item['rows']}, "
            f"approval counts {item['approval_counts']}."
        )
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Write a count-only audit report, or print it when no path is given."""
    parser = argparse.ArgumentParser(description="Audit local data files without modifying them.")
    parser.add_argument("--write", default=None, help="Write the Markdown report to this path.")
    args = parser.parse_args(argv)
    report = audit_repository()
    rendered = render_markdown(report)
    if args.write:
        destination = Path(args.write)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
        print(json.dumps({"ok": True, "wrote": destination.as_posix()}, ensure_ascii=False))
    else:
        print(rendered)
    return 0


def _audit_telegram_dir(root: Path, directory: Path) -> list[dict[str, object]]:
    if not directory.is_dir():
        return []
    reports = []
    for path in sorted(directory.glob("*.jsonl")):
        reports.append(_audit_telegram_file(root, path))
    return reports


def _audit_telegram_file(root: Path, path: Path) -> dict[str, object]:
    records = 0
    invalid = 0
    blank = 0
    missing_text = 0
    empty_text = 0
    missing_id = 0
    missing_date = 0
    missing_url = 0
    bad_url = 0
    emails = 0
    phones = 0
    mentions = 0
    ids: list[int] = []
    languages: dict[str, int] = {}
    scripts: dict[str, int] = {}
    scripts_without_urls: dict[str, int] = {}
    unexpected: set[str] = set()
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                blank += 1
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                invalid += 1
                continue
            if not isinstance(item, dict):
                invalid += 1
                continue
            records += 1
            unexpected.update(set(item) - set(TELEGRAM_FIELDS))
            message_id = item.get("message_id")
            if isinstance(message_id, int):
                ids.append(message_id)
            else:
                missing_id += 1
            text = item.get("text")
            if not isinstance(text, str):
                missing_text += 1
                text = ""
            elif not text.strip():
                empty_text += 1
            if not item.get("message_date"):
                missing_date += 1
            url = item.get("message_url")
            if not isinstance(url, str) or not url.strip():
                missing_url += 1
            elif not url.startswith("https://t.me/"):
                bad_url += 1
            language = str(item.get("language", ""))
            languages[language] = languages.get(language, 0) + 1
            script_label = detect_script(text).label
            scripts[script_label] = scripts.get(script_label, 0) + 1
            without_urls = _URL_RE.sub(" ", text)
            label = detect_script(without_urls).label
            scripts_without_urls[label] = scripts_without_urls.get(label, 0) + 1
            if _EMAIL_RE.search(text):
                emails += 1
            if _PHONE_RE.search(without_urls):
                phones += 1
            if _MENTION_RE.search(without_urls):
                mentions += 1
    duplicate_ids = len(ids) - len(set(ids))
    return {
        "path": _relative(root, path),
        "records": records,
        "blank": blank,
        "invalid": invalid,
        "missing_text": missing_text,
        "empty_text": empty_text,
        "missing_id": missing_id,
        "duplicate_ids": duplicate_ids,
        "missing_date": missing_date,
        "missing_url": missing_url,
        "bad_url": bad_url,
        "languages": languages,
        "scripts": scripts,
        "scripts_without_urls": scripts_without_urls,
        "unexpected_fields": sorted(unexpected),
        "email_records": emails,
        "phone_records": phones,
        "mention_records": mentions,
    }


def _file_section(item: dict[str, object]) -> list[str]:
    return [
        f"### `{item['path']}`",
        "",
        f"- Records: {item['records']}",
        f"- Blank lines: {item['blank']}",
        f"- Invalid JSON lines: {item['invalid']}",
        f"- Missing text: {item['missing_text']}",
        f"- Empty text: {item['empty_text']}",
        f"- Missing ids: {item['missing_id']}",
        f"- Duplicate ids: {item['duplicate_ids']}",
        f"- Missing dates: {item['missing_date']}",
        f"- Missing URLs: {item['missing_url']}",
        f"- URLs outside https://t.me/: {item['bad_url']}",
        f"- Registry language counts: {item['languages']}",
        f"- Script counts: {item['scripts']}",
        f"- Script counts after URL removal: {item['scripts_without_urls']}",
        f"- Unexpected fields: {item['unexpected_fields']}",
        f"- Records with an email pattern: {item['email_records']}",
        f"- Records with a phone pattern after URL removal: {item['phone_records']}",
        f"- Records with an @mention after URL removal: {item['mention_records']}",
        "",
    ]


def _audit_jsonl_dir(root: Path, directory: Path) -> list[dict[str, object]]:
    if not directory.is_dir():
        return []
    reports = []
    for path in sorted(directory.glob("*.jsonl")):
        records = invalid = blank = 0
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                if not line.strip():
                    blank += 1
                    continue
                try:
                    json.loads(line)
                except json.JSONDecodeError:
                    invalid += 1
                    continue
                records += 1
        reports.append(
            {"path": _relative(root, path), "records": records, "blank": blank, "invalid": invalid}
        )
    return reports


def _relative(root: Path, path: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def _audit_benchmarks(root: Path) -> dict[str, object]:
    registry_path = root / "configs" / "datasets.yaml"
    registered: dict[str, dict[str, object]] = {}
    if registry_path.is_file():
        loaded = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
        for entry in loaded.get("datasets", []):
            registered[str(entry["location"]).replace("\\", "/")] = entry
    directory = root / "data" / "raw" / "huggingface"
    files: list[dict[str, object]] = []
    checksum_matches = checksum_mismatches = row_matches = row_mismatches = 0
    if directory.is_dir():
        for path in sorted(directory.rglob("*.tsv")):
            relative = path.relative_to(root).as_posix()
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            counted = _count_tsv(path)
            entry = registered.get(relative)
            sha_match = None if entry is None else digest == entry.get("sha256")
            row_match = None if entry is None else counted["rows"] == entry.get("rows")
            if sha_match is True:
                checksum_matches += 1
            elif sha_match is False:
                checksum_mismatches += 1
            if row_match is True:
                row_matches += 1
            elif row_match is False:
                row_mismatches += 1
            files.append(
                {
                    "path": relative,
                    "rows": counted["rows"],
                    "labels": counted["labels"],
                    "sha256_match": sha_match,
                    "row_match": row_match,
                }
            )
    return {
        "registered_files": len(registered),
        "checksum_matches": checksum_matches,
        "checksum_mismatches": checksum_mismatches,
        "row_matches": row_matches,
        "row_mismatches": row_mismatches,
        "files": files,
    }


def _count_tsv(path: Path) -> dict[str, object]:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, delimiter="\t"))
    rows = [row for row in rows if any(cell.strip() for cell in row)]
    if not rows:
        return {"rows": 0, "labels": {}}
    header = [cell.strip() for cell in rows[0]]
    if "label" in header and ("tweet" in header or "text" in header):
        label_index = header.index("label")
        data = rows[1:]
    elif path.name.startswith("annotators-"):
        return {"rows": len(rows), "labels": {}}
    else:
        label_index = 0
        data = rows
    labels: dict[str, int] = {}
    for row in data:
        if label_index >= len(row):
            continue
        label = row[label_index].strip()
        if label.startswith("__label__"):
            label = label[len("__label__") :]
        labels[label] = labels.get(label, 0) + 1
    return {"rows": len(data), "labels": labels}


def _audit_registry(path: Path, status_field: str) -> dict[str, object]:
    if not path.is_file():
        return {"present": False, "rows": 0, "approval_counts": {}}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        counts: dict[str, int] = {}
        rows = 0
        for row in reader:
            if not any((value or "").strip() for value in row.values()):
                continue
            rows += 1
            status = (row.get(status_field) or "").strip().casefold() or "(blank)"
            counts[status] = counts.get(status, 0) + 1
    return {"present": True, "rows": rows, "approval_counts": counts}


if __name__ == "__main__":
    sys.exit(main())
