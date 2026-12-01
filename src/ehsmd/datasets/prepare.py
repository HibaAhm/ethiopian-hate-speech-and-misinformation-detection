"""Download, map, and audit public Hugging Face datasets.

Original files are written once under ``data/raw/huggingface/``. A second run
does not replace them. Mapped rows keep only the task label that was in the
source file. Sentiment rows are not given a hate label, and hate rows are not
given a sentiment label.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable

import yaml

from ehsmd.config import project_root

CANONICAL_SPLITS = ("train", "validation", "test")


def load_source_document(path: Path | None = None) -> dict[str, Any]:
    """Load the Hugging Face catalog, including sources that were not downloaded."""
    catalog_path = path or (project_root() / "configs" / "huggingface_sources.yaml")
    with catalog_path.open(encoding="utf-8") as handle:
        loaded = yaml.safe_load(handle)
    if not isinstance(loaded, dict):
        raise ValueError("huggingface source catalog must be a mapping")
    sources = loaded.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("huggingface source catalog must contain sources")
    skipped = loaded.get("skipped") or []
    if not isinstance(skipped, list):
        raise ValueError("huggingface skipped entries must be a list")
    return {"sources": sources, "skipped": skipped}


def load_source_catalog(path: Path | None = None) -> list[dict[str, Any]]:
    """Load the Hugging Face sources that should be downloaded."""
    return load_source_document(path)["sources"]


def file_sha256(path: Path) -> str:
    """Return the SHA-256 hex digest of a file on disk."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_table(path: Path, text_column: str, label_column: str) -> list[dict[str, str]]:
    """Read a TSV or CSV snapshot.

    A header row is used when it names the text and label columns. Otherwise
    the first two fields are treated as the configured text and label columns,
    in that order only when the file has exactly those positions declared by
    the caller through ``columns``. This reader expects a header or a file
    whose first row is data and whose fields are exactly ``text_column`` then
    ``label_column`` when no header is present. Callers that need a different
    order pass rows through :func:`read_table_with_columns`.
    """
    return read_table_with_columns(path, [text_column, label_column])


def read_table_with_columns(path: Path, columns: list[str]) -> list[dict[str, str]]:
    """Read a delimited text table into string mappings."""
    raw = path.read_bytes().replace(b"\x00", b"")
    text = raw.decode("utf-8-sig")
    if not text.strip():
        return []
    delimiter = "\t" if text.splitlines()[0].count("\t") >= text.splitlines()[0].count(",") else ","
    rows = list(csv.reader(text.splitlines(), delimiter=delimiter))
    if not rows:
        return []
    header = [cell.strip() for cell in rows[0]]
    expected = {column.casefold() for column in columns}
    if expected <= {cell.casefold() for cell in header}:
        lookup = {cell.casefold(): index for index, cell in enumerate(header)}
        body = rows[1:]
        mapped: list[dict[str, str]] = []
        for row in body:
            if not any(cell.strip() for cell in row):
                continue
            item = {}
            for column in columns:
                index = lookup[column.casefold()]
                item[column] = row[index].strip() if index < len(row) else ""
            mapped.append(item)
        return mapped
    mapped = []
    for row in rows:
        if not any(cell.strip() for cell in row):
            continue
        item = {}
        for index, column in enumerate(columns):
            item[column] = row[index].strip() if index < len(row) else ""
        mapped.append(item)
    return mapped


def map_rows(
    rows: Iterable[dict[str, str]],
    *,
    source_id: str,
    split: str,
    language: str,
    task: str,
    text_column: str,
    label_column: str,
    label_map: dict[str, str],
) -> tuple[list[dict[str, str]], dict[str, int]]:
    """Map source rows onto one task label.

    Unknown labels and empty text are counted and omitted. No second task is
    filled in.
    """
    normalized_map = {key.casefold(): value for key, value in label_map.items()}
    kept: list[dict[str, str]] = []
    stats: dict[str, Any] = {
        "rows": 0,
        "kept": 0,
        "missing_text": 0,
        "unknown_label": 0,
        "labels": {},
    }
    for index, row in enumerate(rows):
        stats["rows"] += 1
        text = row.get(text_column, "")
        raw_label = row.get(label_column, "").strip()
        raw_label = raw_label.removeprefix("__label__")
        if not text.strip():
            stats["missing_text"] += 1
            continue
        mapped = normalized_map.get(raw_label.casefold())
        if mapped is None:
            stats["unknown_label"] += 1
            continue
        kept.append(
            {
                "text_id": f"{source_id}:{split}:{index}",
                "text": text,
                "language": language,
                "task": task,
                "label": mapped,
                "split": split,
                "source_id": source_id,
            }
        )
        stats["kept"] += 1
        stats["labels"][mapped] = stats["labels"].get(mapped, 0) + 1
    return kept, stats


def annotator_label_pairs(
    rows: Iterable[dict[str, str]],
    left_column: str = "annotator_a",
    right_column: str = "annotator_b",
) -> tuple[list[str], list[str]]:
    """Return paired annotator labels. Identifiers and post text are ignored."""
    left: list[str] = []
    right: list[str] = []
    for row in rows:
        first = row.get(left_column, "").strip().removeprefix("__label__").casefold()
        second = row.get(right_column, "").strip().removeprefix("__label__").casefold()
        if not first or not second:
            continue
        left.append(first)
        right.append(second)
    return left, right


def write_jsonl(path: Path, rows: list[dict[str, str]]) -> None:
    """Write mapped rows. An existing mapped file is left unchanged."""
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite mapped dataset: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def snapshot_file(source_bytes: bytes, target: Path) -> bool:
    """Write original bytes once. Return whether a new file was created."""
    if target.exists():
        return False
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(source_bytes)
    return True


def cohen_kappa(left: list[str], right: list[str]) -> float | None:
    """Return Cohen's kappa for two equal-length label lists.

    ``None`` means there were no paired labels to score. This is computed from
    the labels passed in. It is not copied from a paper.
    """
    if len(left) != len(right) or not left:
        return None
    total = len(left)
    observed = sum(a == b for a, b in zip(left, right)) / total
    labels = set(left) | set(right)
    expected = 0.0
    for label in labels:
        expected += (left.count(label) / total) * (right.count(label) / total)
    if expected == 1:
        return 1.0
    return (observed - expected) / (1 - expected)


def exact_overlap(by_split: dict[str, list[str]]) -> dict[str, int]:
    """Count exact text strings shared by split pairs."""
    overlaps: dict[str, int] = {}
    names = [name for name in CANONICAL_SPLITS if name in by_split]
    for index, left_name in enumerate(names):
        for right_name in names[index + 1 :]:
            shared = set(by_split[left_name]) & set(by_split[right_name])
            overlaps[f"{left_name}_and_{right_name}"] = len(shared)
    return overlaps


def build_audit(
    datasets: list[dict[str, Any]],
    overlaps: dict[str, dict[str, int]],
    *,
    agreement_value: float | None = None,
    agreement_by_split: list[dict[str, Any]] | None = None,
    licenses: list[dict[str, str]] | None = None,
    skipped: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Build a validation report that does not mark training as passed.

    A computed kappa can be stored. The minimum and approver stay empty, so
    the training gate still refuses the report.
    """
    invalid = sum(item["unknown_label"] for item in datasets)
    missing = sum(item["missing_text"] for item in datasets)
    if agreement_value is None:
        agreement_note = "No annotator pairs were scored, and no agreement minimum is set."
    else:
        agreement_note = (
            "Cohen's kappa was computed from the local annotator columns. "
            "No agreement minimum is set. Training stays blocked."
        )
    return {
        "status": "audited",
        "annotation_complete": False,
        "dataset_id": "huggingface-public-sentiment-and-hate",
        "approved_by": "",
        "agreement": {
            "metric": "cohen_kappa",
            "value": agreement_value,
            "minimum": None,
            "by_split": agreement_by_split or [],
            "note": agreement_note,
        },
        "licenses": licenses or [],
        "skipped": skipped or [],
        "label_audit": {
            "invalid_records": invalid,
            "missing_labels": missing,
            "datasets": datasets,
        },
        "split_audit": {
            "leakage_checked": True,
            "exact_text_overlap": overlaps,
        },
        "tasks_absent": ["misinformation"],
        "code_switched_text": "not labeled in these datasets",
        "notes": (
            "Mapped labels come from the published datasets. "
            "Language is the dataset language tag, not a new language decision. "
            "This audit does not authorize training."
        ),
    }


def registry_entry(
    *,
    dataset_id: str,
    name: str,
    location: str,
    license_name: str,
    languages: list[str],
    tasks: list[str],
    sha256: str,
    source_url: str,
    rows: int,
) -> dict[str, Any]:
    """One registry record for a file that exists and has a computed checksum."""
    return {
        "id": dataset_id,
        "name": name,
        "location": location,
        "license": license_name,
        "languages": languages,
        "tasks": tasks,
        "sha256": sha256,
        "source_url": source_url,
        "rows": rows,
    }


def write_registry(path: Path, entries: list[dict[str, Any]]) -> None:
    """Rewrite the dataset registry from computed entries."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = yaml.safe_dump({"datasets": entries}, sort_keys=False, allow_unicode=True)
    path.write_text(
        "# Registry of datasets this project has acquired.\n"
        "# Checksums were computed from the local files. Do not edit them by hand.\n"
        + payload,
        encoding="utf-8",
    )


def render_audit_markdown(report: dict[str, Any]) -> str:
    """Render counts only. Post text is not included."""
    lines = [
        "# Public dataset audit",
        "",
        "This file is generated from the local snapshots. It is not a training approval.",
        "",
        f"Status: `{report['status']}`. Training remains blocked.",
        "",
        "Misinformation is not in these datasets. Code-switched text is not labeled.",
        "",
        "| Dataset | Split | Language | Task | Kept | Missing text | Unknown label | Labels |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for item in report["label_audit"]["datasets"]:
        lines.append(
            f"| {item['id']} | {item['split']} | {item['language']} | {item['task']} | "
            f"{item['kept']} | {item['missing_text']} | {item['unknown_label']} | "
            f"{item.get('labels', {})} |"
        )
    lines.extend(["", "## Licenses", ""])
    for item in report.get("licenses") or []:
        note = f" {item['note']}" if item.get("note") else ""
        lines.append(f"- {item['id']}: `{item['license']}`.{note}")
    lines.extend(["", "## Annotator agreement", ""])
    agreement = report["agreement"]
    lines.append(f"Pooled Cohen's kappa: `{agreement['value']}`.")
    lines.append("Agreement minimum: not set. Approver: not set.")
    for item in agreement.get("by_split") or []:
        lines.append(
            f"- {item['id']} {item['split']}: kappa={item['cohen_kappa']} pairs={item['pairs']}"
        )
    lines.extend(["", "## Not downloaded", ""])
    skipped = report.get("skipped") or []
    if not skipped:
        lines.append("None.")
    for item in skipped:
        lines.append(f"- {item.get('id', item.get('hub_id'))}: {item.get('reason', '')}")
    lines.extend(["", "## Exact text overlap between splits", ""])
    for dataset_id, pairs in report["split_audit"]["exact_text_overlap"].items():
        rendered = ", ".join(f"{name}={count}" for name, count in pairs.items()) or "none"
        lines.append(f"- {dataset_id}: {rendered}")
    lines.append("")
    return "\n".join(lines)
