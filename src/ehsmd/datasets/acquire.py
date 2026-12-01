"""Acquire the configured Hugging Face snapshots and audit them.

The download step is separate from mapping so tests can use local files.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ehsmd.config import project_root
from ehsmd.datasets.prepare import (
    annotator_label_pairs,
    build_audit,
    cohen_kappa,
    exact_overlap,
    file_sha256,
    load_source_document,
    map_rows,
    read_table_with_columns,
    registry_entry,
    render_audit_markdown,
    snapshot_file,
    write_jsonl,
    write_registry,
)
from ehsmd.registry import validate_dataset_registry


def download_snapshot(hub_id: str, filename: str) -> bytes:
    """Download one dataset file from the Hugging Face hub."""
    from huggingface_hub import hf_hub_download

    cached = hf_hub_download(repo_id=hub_id, filename=filename, repo_type="dataset")
    return Path(cached).read_bytes()


def prepare_catalog(
    root: Path | None = None,
    *,
    catalog: list[dict[str, Any]] | None = None,
    downloader=download_snapshot,
) -> dict[str, Any]:
    """Snapshot, map, and audit every configured source.

    Existing raw files are kept. The returned report has status ``audited``.
    """
    root = root or project_root()
    skipped: list[dict[str, Any]] = []
    if catalog is None:
        document = load_source_document(root / "configs" / "huggingface_sources.yaml")
        sources = document["sources"]
        skipped = list(document["skipped"])
    else:
        sources = catalog
    raw_root = root / "data" / "raw" / "huggingface"
    processed_root = root / "data" / "processed" / "huggingface"
    entries: list[dict[str, Any]] = []
    dataset_stats: list[dict[str, Any]] = []
    overlaps: dict[str, dict[str, int]] = {}
    licenses: list[dict[str, str]] = []
    pooled_left: list[str] = []
    pooled_right: list[str] = []
    agreement_by_split: list[dict[str, Any]] = []

    for source in sources:
        licenses.append(
            {
                "id": source["id"],
                "license": source["license"],
                "note": source.get("license_note", ""),
            }
        )
        texts_by_split: dict[str, list[str]] = {}
        for file_info in source["files"]:
            split = file_info["split"]
            target = raw_root / source["id"] / f"{split}.tsv"
            if not target.exists():
                snapshot_file(downloader(source["hub_id"], file_info["filename"]), target)
            rows = read_table_with_columns(target, list(source.get("columns") or [source["text_column"], source["label_column"]]))
            mapped, stats = map_rows(
                rows,
                source_id=source["id"],
                split=split,
                language=source["language"],
                task=source["task"],
                text_column=source["text_column"],
                label_column=source["label_column"],
                label_map=source["label_map"],
            )
            processed = processed_root / f"{source['id']}-{split}.jsonl"
            if not processed.exists():
                write_jsonl(processed, mapped)
            relative = target.relative_to(root).as_posix()
            entries.append(
                registry_entry(
                    dataset_id=f"{source['id']}-{split}",
                    name=f"{source['hub_id']} {split}",
                    location=relative,
                    license_name=source["license"],
                    languages=[source["language"]],
                    tasks=[source["task"]],
                    sha256=file_sha256(target),
                    source_url=source["source_url"],
                    rows=stats["rows"],
                )
            )
            dataset_stats.append(
                {
                    "id": source["id"],
                    "split": split,
                    "language": source["language"],
                    "task": source["task"],
                    **stats,
                }
            )
            texts_by_split[split] = [row["text"] for row in mapped]
        overlaps[source["id"]] = exact_overlap(texts_by_split)
        for ann in source.get("annotator_files") or []:
            split = ann["split"]
            target = raw_root / source["id"] / f"annotators-{split}.tsv"
            if not target.exists():
                snapshot_file(downloader(source["hub_id"], ann["filename"]), target)
            columns = list(
                source.get("annotator_columns")
                or ["record_id", "annotator_a", "annotator_b", "gold", "text"]
            )
            rows = read_table_with_columns(target, columns)
            left, right = annotator_label_pairs(rows)
            pooled_left.extend(left)
            pooled_right.extend(right)
            agreement_by_split.append(
                {
                    "id": source["id"],
                    "split": split,
                    "pairs": len(left),
                    "cohen_kappa": cohen_kappa(left, right),
                }
            )

    report = build_audit(
        dataset_stats,
        overlaps,
        agreement_value=cohen_kappa(pooled_left, pooled_right),
        agreement_by_split=agreement_by_split,
        licenses=licenses,
        skipped=skipped,
    )
    validate_dataset_registry({"datasets": entries})
    write_registry(root / "configs" / "datasets.yaml", entries)
    report_path = root / "data" / "validation" / "report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    audit_path = root / "docs" / "dataset_audit.md"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(render_audit_markdown(report), encoding="utf-8")
    return report
