# Data directories

Original and derived datasets stay on disk and out of Git.

| Directory | Role | Git |
| --- | --- | --- |
| `raw/` | Immutable originals from a permitted source | Ignored |
| `interim/` | Working copies during cleaning | Ignored |
| `processed/` | Normalized text ready for annotation or modeling | Ignored |
| `annotated/` | Human labels | Ignored |
| `splits/` | Train, validation, and test files built after the audit | Ignored |
| `validation/` | Validation report read by the training gate | Ignored |

Rules:

- Do not edit or replace a file in `raw/`. Write a new file under `interim/` or `processed/`.
- Do not commit posts, labels, user ids, or session files.
- Add a dataset to `configs/datasets.yaml` only after the file exists and its checksum is computed.
- The training gate reads `validation/report.json`. That file is created by the validation phase, not by hand.
