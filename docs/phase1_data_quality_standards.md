# Phase 1 data quality standards

`python -m collection.quality` reads local files and writes counts. It does not rewrite a raw file, and the report must not quote post text, article text, email addresses, or phone numbers.

## Checks

For Telegram JSONL:

- Record count, blank lines, and invalid JSON lines
- Missing or empty text
- Missing ids and duplicate message ids
- Missing dates and missing or non-`https://t.me/` URLs
- Registry language counts
- Script counts before and after URL removal. Script is not a language label
- Unexpected field names
- Counts of records that match an email pattern, a phone pattern, or an @mention

For benchmark TSV files:

- Row counts and label counts for the gold sentiment and hate-speech files
- SHA-256 compared with `configs/datasets.yaml`
- Annotator files are counted as rows only. Their labels are not treated as a second gold set

For registries:

- Row counts and approval-status counts

A news or misinformation JSONL file, when one exists, is counted. None exists now.

## Rules for later files

- Raw files are append-only. An audit must not rewrite them.
- A duplicate native id is skipped, not deleted from the existing line.
- A damaged JSONL file stops collection. It is not repaired automatically.
- Personal identifiers are a review item. The audit reports how many records matched a pattern. A person decides whether the record can stay in an annotation sample.
- Label distributions are reported from the source file. Missing task labels stay empty. They are not filled from another task.
- The Telegram test batch remains 20 stored messages per channel until the group asks to raise it.

The generated count report is `docs/phase1_quality_audit.md`.
