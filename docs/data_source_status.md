# Data source status

Status after the Phase 1.5 audit. Training is still blocked. Crawling has not started. Preprocessing waits until this audit is reviewed.

## On disk

| Source | Local files | Rows | License recorded for this project | Source documentation |
| --- | ---: | ---: | --- | --- |
| AfriSenti Amharic, `masakhane/afrisenti` | 3 gold TSVs | 9,480 | CC BY-NC-SA 2.0 | https://huggingface.co/datasets/masakhane/afrisenti |
| AfriSenti Afaan Oromoo, `masakhane/afrisenti` | 3 gold TSVs | 14,255 | CC BY-NC-SA 2.0 | https://huggingface.co/datasets/masakhane/afrisenti |
| Amharic hate speech, `uhhlt/amharichatespeechranlp` | 3 gold TSVs and 3 annotator TSVs | 15,001 gold rows, with two annotator labels on each | No SPDX license on the dataset card. The project catalog notes that Ayele et al. 2023 describe the release as permissive. | https://huggingface.co/datasets/uhhlt/amharichatespeechranlp |

The CC BY-NC-SA 2.0 name is the license field stored from the AfriSenti dataset card. The hate-speech card, as recorded in `configs/huggingface_sources.yaml`, does not name an SPDX license. This audit did not add one.

Gold-file checksums match `configs/datasets.yaml`. The annotator checksums are in `docs/dataset_inventory.md`. Those three files are not registry entries.

## Not on disk

| Source | Status |
| --- | --- |
| AfriHate, `afrihate/afrihate` | The dataset card lists Amharic and Oromo files and names the license Apache-2.0. An anonymous download of `data/amh/train.tsv` returned 401 because the data files are gated. No token was used. |
| Telegram messages | The collector exists. `telegram_allowlist` and `channels` are empty, so no messages have been collected. |
| Ethiopian news pages | The collector exists. `web_domain_allowlist` and the news adapter list are empty, so no articles have been collected. |
| Public social-media comments | The collector exists. `social_platform_allowlist` is empty and no official-API client is registered, so no comments have been collected. |
| Labeled misinformation | None of the 12 files contains a misinformation label or an evidence URL. |
| Labeled code-switched text | None of the 12 files contains a code-switch label. Script counts are not that label. |

## Usable for the next experiment design

These sets are usable as published single-task data. Usable here means the files, labels, and splits are real and documented. It does not open training. `training.enabled` remains false, and the validation report status remains `audited`.

| Experiment | Usable files | Limit |
| --- | --- | --- |
| Amharic sentiment | AfriSenti Amharic train, validation, and test | Sentiment only. Test label balance differs from train. Two train rows are Latin-only and stay under the dataset tag `am`. |
| Afaan Oromoo sentiment | AfriSenti Oromo train, validation, and test | Sentiment only. Validation and test share 185 texts. The test file has 14 texts with more than one sentiment label. The validation split has 396 rows. |
| Amharic hate speech | The three gold files, with the annotator files available for agreement | Hate labels only. No hate-target label. Train and test share 1 text. Train has 2 texts with more than one hate label. Cohen's kappa between annotators is 0.4795, 0.4643, and 0.4646 on train, validation, and test. |

AfriSenti and the hate-speech set cannot be joined into one multi-task row. They do not label the same posts, and copying one task's label onto the other file would invent it.

## Additional data required

- A misinformation label set with evidence URLs for any claim label the schema treats as needing a note.
- A code-switched label set. Script mix in the current files is not that annotation.
- An Oromo hate-speech set. AfriHate includes Oromo files and remains gated.
- An access decision for AfriHate if the group wants its Amharic file as a second hate set.
- Permissioned Telegram, news, or social sources before any crawler run. The allowlists stay empty until those decisions are written down.
- A supervisor agreement minimum and an approver before the validation report can pass.
- A reviewed preprocessing step before `text_normalized` is filled.
