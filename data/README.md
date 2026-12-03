# Data directories

Original and derived datasets stay on disk and out of Git.

| Directory | Role | Git |
| --- | --- | --- |
| `archive/` | Frozen copies that must not be edited in place | Ignored except the placeholder |
| `raw/huggingface/` | Acquired benchmark snapshots. Do not move or rewrite them | Ignored |
| `raw/benchmarks/` | Reserved. The snapshots were not moved out of `raw/huggingface/` | Placeholder and README only |
| `raw/telegram/` | Public channel posts, append-only JSONL | Two 20-message test files are tracked. Later posts stay ignored |
| `raw/news/` | Permitted news articles | Ignored except this placeholder |
| `raw/social_media/` | Content from a registered official API | Ignored except this placeholder |
| `raw/misinformation/` | Claim rows with evidence fields, when annotation starts | Ignored except this placeholder |
| `source_registry/` | Approval registries. Collected text is not stored here | Tracked |
| `raw/` | Other immutable originals | Ignored |
| `interim/` | Working copies during cleaning | Ignored |
| `processed/` | Normalized text ready for annotation or modeling | Ignored |
| `annotated/` | Human labels | Ignored |
| `splits/` | Train, validation, and test files built after the audit | Ignored |
| `validation/` | Validation report read by the training gate | Ignored |

Rules:

- Do not edit or replace a line already stored in `raw/`. Collectors may append new records. They do not truncate or rewrite existing lines.
- Do not commit later posts, labels, user ids, or session files. The two 20-message Telegram test files are the exception.
- Add a dataset to `configs/datasets.yaml` only after the file exists and its checksum is computed.
- The training gate reads `validation/report.json`. That file is created by the validation phase, not by hand.
