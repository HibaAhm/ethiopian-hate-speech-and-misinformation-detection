# Ethiopian Social Media Misinformation and Toxic Speech Detection

Group 03 research project. The engine will classify Amharic, Afaan Oromoo, and code-switched social-media text for sentiment, hate speech, and misinformation screening.

This repository has the phase-0 scaffold and the phase-1 collection engine. It does not contain a dataset, a checkpoint, or evaluation results. No Telegram channel, news site, or social platform is enabled.

The library import name is `ehsmd`.

## What you can run now

- Unit tests.
- Telegram, news, and social collectors. Dry-run against the empty configuration exits with code 2.
- A FastAPI app with `/health`, `/tasks`, and a `/predict` route that returns HTTP 503.
- A Streamlit page that explains why scoring is unavailable.

## What is not implemented

- Annotation guidelines beyond the label file.
- Dataset validation reports.
- Model training, including Colab notebooks that fit a model.
- Real predictions, metrics for this project, SHAP, or LIME.

Training stays off in `configs/config.yaml`. The gate in `src/ehsmd/training/gate.py` also requires `data/validation/report.json`, which is not in the repository.

## Repository layout

```text
PROJECT_REQUIREMENTS.md     What the system must do
README.md                   How to run this scaffold
requirements.txt            Python dependencies
.env.example                Credential template; copy to .env
pyproject.toml              Package metadata and pytest path
configs/                    Labels, paths, model candidates, dataset registry
docs/implementation_plan.md Phased plan and future commit messages
src/ehsmd/                  Library code
  collection/               Telegram, news, and official-API social collectors
  preprocessing/            Unicode cleanup and script detection
  annotation/               Label-schema validation
  training/                 Gate that blocks fitting
  evaluation/               Metric function for caller-supplied labels
  explainability/           Interface that refuses to explain
  inference/                Prediction service that refuses to score
data/                       Empty, gitignored dataset folders
notebooks/colab/            Reserved for GPU experiments
models/                     Reserved for checkpoints, not committed
evaluation/                 Reserved for reports and figures
explainability/             Reserved for SHAP and LIME outputs
backend/                    FastAPI app
frontend/                   Streamlit app
tests/                      Unit tests
```

`models.selected` in `configs/config.yaml` is null. The candidate model ids are published checkpoints to compare later. They have not been fine-tuned here, and their published papers are not results for this project.

## Requirements

- Python 3.11 is the project interpreter. Create the virtual environment with 3.11 when it is installed. The scaffold uses only 3.11-compatible syntax.
- The packages in `requirements.txt`. Phase-0 tests need PyYAML, Pydantic, FastAPI, HTTPX, and pytest. Torch, Transformers, Telethon, Scrapy, SHAP, and LIME are for later phases.

## Setup

From the repository root in PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Leave the Telegram fields in `.env` empty until collection is approved. Do not commit `.env` or any `*.session` file.

If `py -3.11` is not available, install Python 3.11 and run the same commands. Do not point the project at an older interpreter.

Editable install, optional:

```powershell
pip install -e .
```

## Tests

```powershell
pytest
```

The tests check configuration, text cleanup, the label schema, collection, the training gate, macro-F1 arithmetic, and the API. Collection tests use synthetic text. They do not call Telegram or a public site.

## Collection

Set `PYTHONPATH` so the `ehsmd` package imports, then dry-run each collector:

```powershell
$env:PYTHONPATH = "src"
python -m ehsmd.collection telegram --dry-run
python -m ehsmd.collection news --dry-run
python -m ehsmd.collection social --dry-run
```

Each command currently exits with code 2 because no source is approved. Details, live commands, and the resume rules are in `docs/collection_guide.md`. Permissions are in `docs/data_sources.md`.

## API

```powershell
uvicorn backend.main:app --reload
```

Then open:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/tasks`
- `http://127.0.0.1:8000/docs`

Example of the expected refusal. `curl.exe` is the Windows executable, not the PowerShell `curl` alias:

```powershell
curl.exe -s -w "`nHTTP %{http_code}`n" -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d "{\"text\":\"ሰላም\",\"task\":\"sentiment\"}"
```

The response is HTTP 503 with a message that no model is available.

## Streamlit

In a second terminal, from the repository root:

```powershell
streamlit run frontend/streamlit_app.py
```

Submit a post. The page reports that inference is unavailable. It does not call the API and it does not show a class or a probability.

## Configuration

| File | Use |
| --- | --- |
| `configs/config.yaml` | Paths, tasks, collection allowlists, training switch, model candidates |
| `configs/collection.yaml` | Channel list, news adapters, social platforms, page size, and retries |
| `configs/labels.yaml` | Annotation labels |
| `configs/datasets.yaml` | Acquired datasets only. It starts empty. |
| `.env` | Telegram credentials and the local model directory |

Change allowlists, seeds, and paths in these files. Do not put secrets in YAML.

## Data and weights

`data/raw/` is append-only. Collectors add new JSONL and CSV lines and do not rewrite existing lines. One-shot files still go through `ehsmd.storage.raw_output_path`, which refuses to replace an existing file. Derived files go to `data/interim/` or `data/processed/`.

Checkpoints belong in `models/` or on Google Drive. Git ignores dataset files and weights. See `data/README.md` and `models/README.md`.

## Colab

GPU experiments will be notebooks under `notebooks/colab/`. Keep Colab's CUDA PyTorch install unless you mean to replace it. Read tokens from Colab secrets, and read data from Drive or another store outside Git. The training gate applies there as well.

## Next step

Approve a source and follow `docs/collection_guide.md`. Do not enable `training.enabled` and do not add a validation report by hand.
