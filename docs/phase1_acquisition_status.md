# Phase 1 acquisition status

Status on 1 December 2026. Approval values below are the values in the CSV files. This phase did not change them and did not collect from a pending row.

## Public benchmarks

Acquired and checksum-checked: AfriSenti Amharic, AfriSenti Afaan Oromoo, and the Amharic hate-speech gold splits, plus the three hate-speech annotator files. See `docs/phase1_data_inventory.md` for row counts.

Not acquired: AfriHate Amharic and Afaan Oromoo splits. The catalog records that the TSV download returned 401. No token was used to bypass that gate.

## Telegram

The collector at `src/collection/telegram/telegram_collector.py` reads `data/source_registry/telegram_sources.csv`. A row is collected only when `approval_status` is `approved` after trimming whitespace and ignoring case. The collector does not write approval back to the CSV.

A run stores at most 20 messages in `data/raw/telegram/{username}.jsonl`. If the file already has message ids, later runs append only new ids until the file reaches 20. Duplicate ids are skipped. A damaged JSONL file stops the run and is not rewritten. Private channels, groups, megagroups, users, and invite links are refused. Flood waits and temporary network errors are retried inside the existing retry policy. Credential values are redacted from error text.

`--channel` limits a run to one registry username. A pending or missing username exits before Telegram is contacted. `--dry-run` reports the channel and the output path and does not download messages. With no `--channel`, every approved row is selected. The dry-run on 1 December 2026 reported `fanatelevision` and `afanoromofana` and left both JSONL files unchanged.

### Collected channels

| Username | Language | Identity | Public access | Verification | Research use | Permission record | Approval |
| --- | --- | --- | --- | --- | --- | --- | --- |
| fanatelevision | am | Registry note: Fana Media Corporation - Amharic. Stored title: Fana Media Corporation S.C (FMC) | 20 public posts stored | Collected through the public-broadcast check | Small Amharic news sample. Hiba reviewed 19 messages as am. Message 113530 remains unknown | Hiba reconfirmed the source on 2026-12-02. Terms review is not documented | approved |
| afanoromofana | om | Registry note: Fana Media Corporation - Afaan Oromoo. Stored title: FMC Afaan Oromoo | 20 public posts stored | Collected through the public-broadcast check | Small Afaan Oromoo sample. Hiba reviewed all 20 messages as om | Hiba reconfirmed the source on 2026-12-02. Terms review is not documented | approved |

The registry currently marks `afanoromofana` as `approved`, and `data/raw/telegram/afanoromofana.jsonl` already contains 20 messages. This phase did not approve it and did not collect it again. On 2026-12-02, Hiba, the sole researcher, reconfirmed both collected channels in `data/source_registry/source_approval_records.csv`. The terms field remains `not_documented`, and `approval_decision` remains `needs_human_documentation`. The four pending rows were not changed. The telegram approval column was not changed.

### Channels left pending

These rows were not contacted.

| Username | Language | Claimed identity in the registry notes | What was not established |
| --- | --- | --- | --- |
| tikvahethiopia | am | Tikvah Ethiopia - Amharic | Authenticity, public access, terms, and approval |
| ebcnewsnow | am | Ethiopian Broadcasting Corporation - Amharic | Authenticity, public access, terms, and approval |
| tikvahethafaanoromoo | om | Tikvah Afaan Oromoo | Authenticity, public access, terms, and approval |
| OBN_VoiceOfthepeople | om | Oromia Broadcasting Network - Afaan Oromoo | Authenticity, public access, terms, and approval |

A pending row is not evidence that the channel is authentic, neutral, or permitted. To collect one later, the team records the permission decision, sets only that row to `approved`, runs a dry-run, and then collects at most 20 messages. This phase does not do that step.

## Language review sheet

`data/source_registry/telegram_language_review.csv` has one row for each of the 40 stored messages. Hiba completed the human language review on 2026-12-02. Nineteen `fanatelevision` rows are `am` and `reviewed`. All 20 `afanoromofana` rows are `om` and `reviewed`. Message 113530 remains `unknown` and `needs_manual_review`. Original language estimates were kept. The JSONL files were not rewritten.

## Investigated but not acquired

`data/source_registry/investigated_datasets.csv` records English sentiment, hate, toxicity, and claim datasets, AfriSwitch code-switch speech, and two Afaan Oromoo hate-speech sources. Every row is `not_downloaded`. Write-ups are `docs/english_dataset_acquisition.md`, `docs/codeswitch_dataset_acquisition.md`, and `docs/oromo_hate_speech_acquisition.md`.

AfriHate Oromo remains gated. Ababu and Woldeyohannis 2022 reports 12,812 Facebook items, and a later survey says that dataset is not public. Amharic hate labels were not transferred.

No suitable social-media code-switch training set was found. AfriSwitch is a non-commercial speech evaluation set and was not downloaded. Parallel Amharic-English sentences are not code-switched posts.

## News

`data/source_registry/news_sources.csv` has six candidate sites. Every row is `permission_status=not_reviewed` and `approval_status=pending`. The dry-run refused them and requested no page.

`src/collection/news/news_collector.py` will store an article only when a row is both `approved` and `reviewed_allowed`, a test or future fetcher supplies the article, and the supplied robots.txt allows the URL. The command line itself never downloads a page. Restricted articles are skipped. Output would go to `data/raw/news/{source-slug}.jsonl`, separate from the benchmark files. No news file exists yet.

Oromia Broadcasting Network is listed without a website URL because that URL was not confirmed here.

`docs/news_permission_review.md` records the 1 December 2026 checks. `www.fanabc.com` did not resolve. `ebc.et/robots.txt` returned 404. `addisstandard.com/robots.txt` returned 403. BBC `robots.txt` forbids scraping and dataset creation. No article was downloaded, and no approval status was changed.

## Social media

`data/source_registry/social_media_sources.csv` records Telegram as already governed by the Telegram registry. News comments, Facebook, X, TikTok, and YouTube are pending. No official API client is registered for those platforms, and no posts were collected. The plan is `docs/social_media_data_collection_plan.md`.

## Misinformation

No claim has been labeled. `data/raw/misinformation/` is empty. Nine candidate evidence publishers are listed as pending in `data/source_registry/misinformation_sources.csv`.

`data/source_registry/misinformation_claim_candidates.csv` lists two HaqCheck claim pages, plus index pages for HaqCheck, Ethiopia Check, AFP Fact Check, and PesaCheck. `project_claim_label` is empty on every row. The publisher wording on those pages was not copied into a project label. Evidence URLs were not filled where the retrieved page did not contain one. Unverified is not treated as false.

The label set `supported`, `contradicted`, `unverified`, and `not_checkable` is proposed and is waiting for supervisor approval. It is not the set in `configs/labels.yaml`.

## Annotation still required

The 40 Telegram messages need human labels before they can be used for sentiment, hate speech, or misinformation. Source gold labels on the benchmark files are not a substitute for those new messages.
