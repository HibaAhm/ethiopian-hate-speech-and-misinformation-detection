# Project requirements

Group 03 — Ethiopian Social Media Misinformation and Toxic Speech Detection Engine.

Status: phase 0 scaffold. Collection, annotation, training, evaluation, and model serving are specified here and scheduled in `docs/implementation_plan.md`. They are not implemented yet.

## Purpose

Build a multilingual text classifier for public Ethiopian social-media posts in Amharic, Afaan Oromoo, and code-switched text. The system has three separate tasks:

1. Sentiment analysis.
2. Hate speech detection.
3. Misinformation screening.

The engine is a research and demonstration system for the university project. It is not a moderation product, and a model score is not a finding of fact.

## Users

- Group members who collect, annotate, train, and evaluate.
- A supervisor who approves the label guide, the agreement threshold, and the validation report.
- A reviewer who runs the API or the Streamlit demo after a checkpoint exists.

## Languages

| Code | Language | Script note |
| --- | --- | --- |
| `am` | Amharic | Ge'ez (Ethiopic) |
| `om` | Afaan Oromoo | Latin Qubee |
| `mixed` | Code-switched text | Ethiopic plus Latin, or more than one language in Latin script |
| `en` | English span | Used inside mixed posts, not as a fourth project language |
| `unknown` | Could not be tagged | Kept so uncertain items are not forced into a language |

Script detection can separate Ethiopic, Latin, and mixed-script text. It cannot tell Afaan Oromoo from English. That decision stays with annotators until a later language-identification experiment is justified by data.

## Tasks and labels

Labels live in `configs/labels.yaml` so the schema can be changed before annotation is locked.

Sentiment: `negative`, `neutral`, `positive`.

Hate speech: `none`, `offensive`, `hate`. Offensive or hate also takes a target: ethnicity, religion, gender, politics, other, or unspecified. `none` has no target.

Misinformation screening: `no_claim`, `unverified`, `misleading`, `supported`, `not_applicable`. Claim labels require a written note. `supported` and `misleading` mean the annotator recorded a source, not that the model discovered the truth.

The three labels are independent. A post can be positive in sentiment and still be annotated for hate. A greeting can be neutral, non-hateful, and `no_claim`.

## Functional requirements

### Collection

- Read public Telegram posts with Telethon, and public web pages with BeautifulSoup or Scrapy, only from an allowlist.
- Refuse to start when credentials or the allowlist are missing.
- Store originals under `data/raw/` and refuse to overwrite them.
- Keep API keys and session files out of Git.

### Preprocessing

- Normalize Unicode to NFC, strip zero-width characters, and collapse whitespace.
- Preserve Ethiopic punctuation.
- Record script mix without assigning a language label to Latin-only text.
- Write derived text to `data/interim/` or `data/processed/`, never back into `raw/`.

### Annotation

- Validate every record against the label schema before it enters a split.
- Store annotator ids as opaque codes.
- Keep raw posts and label files outside Git.
- Measure inter-annotator agreement before any model is trained.

### Training

- Do not start training until annotation is complete and `data/validation/report.json` passes the gate in `src/ehsmd/training/`.
- Run GPU work in Google Colab.
- Keep checkpoints outside Git.
- Record the model id, seed, data checksum, and config with every run.

### Evaluation

- Report each task separately.
- Use macro-F1 as the primary score, with per-class precision and recall, and slice the test set by language and by code-switching.
- Do not publish a number that was not produced by a saved run on a real split.

### Explainability

- Run SHAP or LIME only on a validated checkpoint.
- Treat token highlights on Ge'ez and on code-switched text as illustrations, and review them by hand.

### Demo

- FastAPI exposes health, task list, and prediction.
- Streamlit provides a text box for the same tasks.
- Until a checkpoint is registered, both surfaces say that no model is available. They do not show a placeholder label.

## Non-functional requirements

- Python 3.11, with libraries listed in `requirements.txt`.
- Modular packages under `src/ehsmd/` for collection, preprocessing, annotation, training, evaluation, explainability, and inference.
- Adjustable parameters in `configs/`. Secrets in `.env` only.
- Unit tests for the behavior each phase adds.
- A short docstring on every major module.
- Reproducible Colab runs: seed, package versions, data checksum, and the selected model id.

## Privacy and permissions

- Collect only sources the group is allowed to use. Public does not always mean reusable.
- Follow site terms, `robots.txt`, and the university ethics process before collection starts.
- Do not collect private messages or profiles.
- Do not commit names, phone numbers, usernames, or raw posts.
- Annotators see the text they need to label. They do not need a publisher's contact details.

## Out of scope for the current phase

- Downloading or scraping data.
- Writing an annotation guide beyond the schema in `configs/labels.yaml`.
- Training, fine-tuning, or evaluating a model.
- Returning predictions or explanation highlights.
- Claiming accuracy, agreement, or dataset size.

## Acceptance for the full project

The project is complete only when all of the following are true:

- A permitted dataset is registered with a checksum in `configs/datasets.yaml`.
- Annotation is finished, agreement is measured, and the validation report passes the training gate.
- Each task has a saved evaluation on a held-out split, sliced by language, with no handwritten metrics.
- The API and Streamlit app load that checkpoint and document its limits.
- Large data and weights remain outside Git.

Phase 0 is complete when the repository matches the layout in `README.md`, the tests pass, and training stays blocked.
