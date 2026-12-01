# Data directories

Original and derived datasets stay on disk and out of Git.

| Directory | Role | Git |
| --- | --- | --- |
| `raw/telegram/` | Public channel posts, append-only JSONL and CSV | Ignored except this placeholder |
| `raw/news/` | Permitted news articles and comments | Ignored except this placeholder |
| `raw/social_media/` | Comments from a registered official API | Ignored except this placeholder |
| `raw/` | Other immutable originals | Ignored |
| `interim/` | Working copies during cleaning | Ignored |
| `processed/` | Normalized text ready for annotation or modeling | Ignored |
| `annotated/` | Human labels | Ignored |
| `splits/` | Train, validation, and test files built after the audit | Ignored |
| `validation/` | Validation report read by the training gate | Ignored |

Rules:

- Do not edit or replace a line already stored in `raw/`. Collectors may append new records. They do not truncate or rewrite existing lines.
- Do not commit posts, labels, user ids, or session files.
- Add a dataset to `configs/datasets.yaml` only after the file exists and its checksum is computed.
- The training gate reads `validation/report.json`. That file is created by the validation phase, not by hand.
