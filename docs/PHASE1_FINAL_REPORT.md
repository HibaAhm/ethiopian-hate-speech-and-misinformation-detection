# Phase 1 final report

Group 03 — Ethiopian Social Media Misinformation and Toxic Speech Detection Engine.

Date of this report: 1 December 2026. Counts were read from the local files. Phase 1 is **partially complete**. Collection infrastructure and the public sentiment and hate-speech snapshots are in place. A second pass on 1 December 2026 documented the missing approvals, prepared human language-review rows, and investigated English, code-switch, Oromo hate-speech, news-permission, and fact-check sources. Those investigations did not add new raw data. Misinformation annotation, news articles, four Telegram channels, a local English dataset, and a social-media code-switch dataset are still missing.

## 1. Objectives

Phase 1 acquires data for three tasks: sentiment, hate speech, and evidence-based misinformation. The target languages are Amharic, Afaan Oromoo, English, and code-switched Ethiopian social media text. Training was not an objective of this phase and was not started.

## 2. Repository inventory

`src/ehsmd` holds the original package, including the Hugging Face snapshot code and the older allowlist collector. `src/collection` holds the registry Telegram collector, the registry news collector, and the read-only quality audit. Registries are under `data/source_registry/`. Benchmark snapshots remain under `data/raw/huggingface/` and were not moved. The full inventory is `docs/phase1_data_inventory.md`.

Google Drive is named in the README as a place for checkpoints. No Drive dataset manifest is stored in this repository.

## 3. Benchmark acquisition

Acquired:

| Source | Task | Language | Gold rows |
| --- | --- | --- | ---: |
| masakhane/afrisenti | sentiment | Amharic | 9480 |
| masakhane/afrisenti | sentiment | Afaan Oromoo | 14255 |
| uhhlt/amharichatespeechranlp | hate speech | Amharic | 15001 |

The nine gold files match the checksums and row counts in `configs/datasets.yaml`. Three annotator TSVs (15,001 rows in total) are stored for agreement analysis and are not registered as training sets. Nine processed JSONL files repeat the gold row counts. AfriSenti is recorded as CC BY-NC-SA 2.0. The hate-speech dataset card has no SPDX license in the registry.

Not acquired: AfriHate Amharic and Afaan Oromoo. The catalog records a 401 on the TSV download. No bypass was attempted.

The benchmark files contain no misinformation labels and no code-switch labels.

## 4. Telegram collection

The session file `sessions/ehsmd_research.session` is present and gitignored. This phase did not print credentials or session contents.

| Channel | Approval | Messages | Output |
| --- | --- | ---: | --- |
| fanatelevision | approved | 20 | `data/raw/telegram/fanatelevision.jsonl` |
| afanoromofana | approved | 20 | `data/raw/telegram/afanoromofana.jsonl` |
| tikvahethiopia | pending | 0 | none |
| ebcnewsnow | pending | 0 | none |
| tikvahethafaanoromoo | pending | 0 | none |
| OBN_VoiceOfthepeople | pending | 0 | none |

Stored titles from Telegram are "Fana Media Corporation S.C (FMC)" and "FMC Afaan Oromoo". Registry languages are `am` and `om`. A dry-run of the approved rows reported those two channels, wrote 0 messages, and did not change either JSONL file.

`afanoromofana` is approved in the CSV and already has 20 messages. On 2026-12-02, Hiba, the sole researcher, reconfirmed both collected channels. `permission_terms_review` is still `not_documented`, and `approval_decision` is still `needs_human_documentation`. The telegram approval column was not changed.

Pending channels were not treated as authentic or permitted. They were not contacted.

The collector supports `--channel`, `--dry-run`, and `--max-messages` up to 20. It resumes by skipping stored message ids until a channel file reaches 20. It refuses private chats, groups, invite links, and a damaged JSONL file.

## 5. News

Six candidate sites are in `data/source_registry/news_sources.csv`. All are `not_reviewed` and `pending`. `docs/news_permission_review.md` records robots.txt checks made on 1 December 2026. Fana's registered host did not resolve, EBC returned 404, Addis Standard returned 403, and the BBC file forbids scraping and dataset creation. No article file exists. Live download stays disabled.

## 6. Social media

Telegram is the only social source with stored posts. News comments, Facebook, X, TikTok, and YouTube are pending. No scraper was run. The plan is `docs/social_media_data_collection_plan.md`.

## 7. Misinformation

Zero project claim labels. `data/source_registry/misinformation_claim_candidates.csv` has two HaqCheck claim pages and four organization or index pages. Evidence URLs are blank because a resolvable evidence link was not extracted. Publisher verdicts were not copied into `project_claim_label`. The proposed labels `supported`, `contradicted`, `unverified`, and `not_checkable` remain pending supervisor approval and were not written into `configs/labels.yaml`. Unverified is not defined as false. No post was called misinformation by this project.

## 8. Languages represented

| Language | Where it appears |
| --- | --- |
| Amharic | AfriSenti 9,480 sentiment rows; hate speech 15,001 gold rows; 20 Fana Telegram messages tagged `am` |
| Afaan Oromoo | AfriSenti 14,255 sentiment rows; 20 Fana Oromo Telegram messages tagged `om` |
| English | No local benchmark file. Public English sets were investigated and left `not_downloaded` |
| Code-switched | No local corpus. AfriSwitch was identified as a non-commercial speech test set and was not downloaded |

Hiba completed the human language review on 2026-12-02. The sheet is `data/source_registry/telegram_language_review.csv`. Nineteen Fana Amharic messages are `am`, all 20 Afaan Oromoo messages are `om`, and message 113530 remains `unknown`.

## 9. Dataset counts

- Benchmark TSV files: 12
- Registered gold rows: 9,480 + 14,255 + 15,001 = 38,736
- Annotator rows used for agreement, not as a training set: 15,001
- Telegram messages: 40
- News articles: 0
- Other social posts: 0
- Misinformation claims labeled by this project: 0
- Investigated datasets recorded and not downloaded: 14
- Candidate fact-check rows with an empty project label: 6

## 10. Data quality

`docs/phase1_quality_audit.md` is the generated count report.

Telegram: 20 and 20 valid records, 0 blank lines, 0 invalid JSON, 0 missing text, 0 duplicate ids, 0 missing dates, 0 missing URLs, 0 unexpected fields, 0 email patterns, 0 phone patterns, 0 @mentions after URL removal.

Benchmarks: 9 checksum matches, 0 mismatches, 9 row-count matches, 0 mismatches.

Raw files were not modified by the audit. The two Telegram files stayed at 18,896 bytes and 17,819 bytes.

## 11. Permission status

- Telegram: two rows say `approved`. Hiba reconfirmed them on 2026-12-02. Terms review is still not documented, and the approval decision was not changed. Four rows are pending.
- News: six rows `not_reviewed` / `pending`. BBC robots.txt forbids dataset creation. The other checks did not produce permission.
- Social platforms other than Telegram: `not_reviewed` / `pending`.
- Misinformation publishers: nine rows `not_reviewed` / `pending`.
- Benchmarks: AfriSenti license is recorded. The hate-speech license is not stated on the dataset card. AfriHate was not accessed past the gate.

## 12. Limitations and missing data

- No project misinformation labels. Two fact-check pages are listed, without evidence URLs and without a project verdict.
- No local Oromo hate-speech file. AfriHate is gated. The 12,812-item 2022 Facebook set is reported as not public.
- No local English file and no local code-switched social-media file. Public candidates are documented and not downloaded.
- Telegram coverage is two channels and 20 messages each.
- Amharic message 113530 remains unknown because it contains only a URL. The other 39 Telegram messages have a human language from Hiba.
- News and other social platforms were not collected.
- Agreement minimum and training approver in `docs/annotation_governance.md` are still unset.

## 13. Remaining tasks

1. A terms review for `fanatelevision` and `afanoromofana` is still missing. Hiba reconfirmed the sources on 2026-12-02, and `permission_terms_review` stays `not_documented`.
2. Message 113530 still needs a later decision if it is to be used as language text. Hiba left it `unknown`.
3. Decide whether any pending Telegram row should be approved. Do not collect it before that decision.
4. Do not approve the BBC rows for dataset creation on the robots.txt text already read. The other news rows still need a terms decision.
5. Have the supervisor accept or replace the pending misinformation labels before any candidate row is labeled.
6. Decide whether to request gated AfriHate access. Do not bypass the gate, and do not transfer Amharic hate labels to Oromo.
7. Decide whether CC BY-NC-SA 4.0 AfriSwitch transcripts are acceptable as an evaluation set. They do not replace social-media code-switch annotation.
8. Keep training blocked until annotation and the validation report pass the existing gate.

## 14. Recommendations for Phase 2

Use the benchmark files for sentiment and Amharic hate speech only after the known quality issues in the Phase 2A reports are stated with the scores. Do not merge those files into fabricated multi-task labels. Do not start preprocessing that changes the snapshots. The next data work is a supervised decision on misinformation labels and a terms review for the two Telegram channels Hiba reconfirmed, not a larger crawl.

## 15. Completed and pending

Completed:

- Benchmark snapshot, checksum registry, and prior audit reports
- Telegram collector with channel selection, dry-run, 20-message cap, resume, and duplicate checks
- 40 collected public Telegram messages
- News, social, and misinformation registries and workflows, all uncollected
- Read-only quality audit and tests
- Approval-record template, 40-row language review sheet, and investigated-dataset registry. No new raw files.
- Hiba's language review on 2026-12-02: 19 Amharic, 20 Afaan Oromoo, and message 113530 left unknown.

Pending:

- Terms review for the two reconfirmed Telegram channels
- Four Telegram channels
- All news sources
- All non-Telegram social sources
- Project misinformation labels and evidence URLs
- A local English dataset and a local code-switched social-media dataset
- AfriHate and the unpublished 2022 Oromo Facebook set
- Annotation, agreement threshold, and training approval
