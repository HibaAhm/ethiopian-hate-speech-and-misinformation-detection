# Phase 1 data inventory

Inventory of the repository on 1 December 2026. Counts come from the local files. Nothing in this list was inferred from a paper table.

## Repository layout

The project package is `ehsmd` under `src/ehsmd`. Registry-based collectors live under `src/collection`. Tests live under `tests/`. Configuration lives under `configs/`. Original benchmark snapshots live under `data/raw/huggingface/` and were not moved.

| Path | Role |
| --- | --- |
| `configs/datasets.yaml` | Checksums and row counts for the nine gold benchmark splits |
| `configs/huggingface_sources.yaml` | Hugging Face catalog, including the skipped AfriHate entry |
| `configs/labels.yaml` | Project label schema. Misinformation labels there are not the pending claim labels |
| `configs/collection.yaml` | Older allowlist collector. Channels, news adapters, and social platforms are empty |
| `data/source_registry/telegram_sources.csv` | Telegram approval registry |
| `data/source_registry/news_sources.csv` | News candidates. All pending |
| `data/source_registry/social_media_sources.csv` | Social platform plan. No new collection |
| `data/source_registry/misinformation_sources.csv` | Candidate evidence publishers. None collected |
| `data/raw/huggingface/` | 12 benchmark TSV files |
| `data/processed/huggingface/` | Nine mapped JSONL files derived from the gold TSVs |
| `data/raw/telegram/` | Two collected channel files, 20 messages each |
| `data/raw/news/` | Empty |
| `data/raw/social_media/` | Empty |
| `data/raw/misinformation/` | Empty |
| `data/raw/benchmarks/` | Placeholder only. Snapshots were not copied here |
| `sessions/` | Local Telethon session. Gitignored. Not read for this inventory |

Google Drive is mentioned in `README.md`, `models/README.md`, and `docs/implementation_plan.md` as a place for model checkpoints. This repository does not contain a Google Drive dataset manifest or a downloaded Drive export.

## Benchmark datasets already acquired

Nine gold files are registered in `configs/datasets.yaml`. Three annotator files sit beside the hate-speech gold files and are not training rows. The audit on 1 December 2026 matched all nine registered checksums and row counts.

| Dataset | Task | Language | Split | Rows |
| --- | --- | --- | ---: | ---: |
| masakhane/afrisenti | sentiment | am | train | 5984 |
| masakhane/afrisenti | sentiment | am | validation | 1497 |
| masakhane/afrisenti | sentiment | am | test | 1999 |
| masakhane/afrisenti | sentiment | om | train | 11763 |
| masakhane/afrisenti | sentiment | om | validation | 396 |
| masakhane/afrisenti | sentiment | om | test | 2096 |
| uhhlt/amharichatespeechranlp | hate speech | am | train | 12000 |
| uhhlt/amharichatespeechranlp | hate speech | am | validation | 1500 |
| uhhlt/amharichatespeechranlp | hate speech | am | test | 1501 |
| uhhlt/amharichatespeechranlp annotators | agreement only | am | train | 12000 |
| uhhlt/amharichatespeechranlp annotators | agreement only | am | validation | 1500 |
| uhhlt/amharichatespeechranlp annotators | agreement only | am | test | 1501 |

Gold totals: Amharic sentiment 9,480 rows, Afaan Oromoo sentiment 14,255 rows, Amharic hate speech 15,001 rows. AfriSenti license recorded in the registry is `cc-by-nc-sa-2.0`. The hate-speech card license recorded in the registry is `not-stated-on-dataset-card`.

AfriHate (`afrihate/afrihate`) is listed under `skipped` in `configs/huggingface_sources.yaml`. Its data files were not downloaded. The earlier acquisition recorded a 401 response for the TSV files.

These files do not contain misinformation labels, code-switch labels, or English sentiment or hate-speech labels.

## Telegram data already collected

| File | Records | Registry language | Channel title stored from Telegram | Collection time (UTC) |
| --- | ---: | --- | --- | --- |
| `data/raw/telegram/fanatelevision.jsonl` | 20 | am | Fana Media Corporation S.C (FMC) | 2026-12-01T16:47:13+00:00 |
| `data/raw/telegram/afanoromofana.jsonl` | 20 | om | FMC Afaan Oromoo | 2026-12-01T17:04:39+00:00 |

Both files are valid JSONL with the fields `message_id`, `channel_name`, `channel_username`, `text`, `message_date`, `message_url`, `collection_date`, and `language`. Neither file has a duplicate message id. The quality audit found no email pattern, phone pattern, or @mention after URL removal. `language` is the registry tag, not a per-message language decision.

`docs/telegram_language_review.md` estimates 19 of the Fana Amharic messages as Amharic and one, message id 113530, as unknown. No equivalent human language review has been written for `afanoromofana.jsonl`. Its 20 records are Latin script, which is expected for Afaan Oromoo in Qubee and is not by itself an English decision.

## Sources awaiting approval

Telegram rows still `pending`:

| Username | Registry language | Notes in the registry |
| --- | --- | --- |
| tikvahethiopia | am | Tikvah Ethiopia - Amharic |
| ebcnewsnow | am | Ethiopian Broadcasting Corporation - Amharic |
| tikvahethafaanoromoo | om | Tikvah Afaan Oromoo |
| OBN_VoiceOfthepeople | om | Oromia Broadcasting Network - Afaan Oromoo |

No messages were collected from these four rows. Their public accessibility was not checked in this phase.

All six news rows, all nine misinformation evidence rows, and the non-Telegram social rows are `pending`. No news article, social post, or misinformation claim file was created.

## Data that still needs acquisition

- Oromo hate speech. AfriHate was not downloaded.
- English sentiment, hate speech, and social posts.
- Code-switched Ethiopian social media text.
- A labeled misinformation corpus. None is present.
- News articles. The collector is ready and every news row is pending.
- Larger Telegram samples. The current cap is 20 stored messages per channel.

## Data that requires annotation

- The 40 Telegram messages have no sentiment, hate-speech, or misinformation labels.
- Benchmark sentiment and hate labels are source gold labels. They are not new project annotations.
- Misinformation claim labels have not been applied to any row.
- `configs/labels.yaml` and the pending claim-level label set in `docs/misinformation_label_guidelines.md` are not the same list. The supervisor has not chosen one.

## Collection code and tests

| Entry point | What it reads |
| --- | --- |
| `python -m collection.telegram` | `data/source_registry/telegram_sources.csv` |
| `python -m collection.news` | `data/source_registry/news_sources.csv` |
| `python -m collection.quality` | Local JSONL, TSV, and registry files. Read only |
| `python -m ehsmd.collection` | `configs/collection.yaml` allowlists, which are empty |
| `python -m ehsmd.datasets` | Hugging Face catalog. Already used to snapshot the 12 files |

Telegram tests: `tests/test_telegram_registry_collector.py` and `tests/collection/test_telegram_registry_safety.py`. News tests: `tests/collection/test_news_registry.py`. Audit tests: `tests/collection/test_quality_audit.py`.

## Dataset documentation already in the repository

These files were left unchanged:

`docs/dataset_inventory.md`, `docs/dataset_quality_report.md`, `docs/label_mapping_report.md`, `docs/data_source_status.md`, `docs/amharic_sentiment_investigation.md`, `docs/oromo_sentiment_investigation.md`, `docs/hate_speech_agreement_analysis.md`, `docs/annotation_governance.md`, `docs/preprocessing_plan.md`, `docs/dataset_audit.md`, `docs/telegram_collection_audit.md`, and `docs/telegram_language_review.md`.
