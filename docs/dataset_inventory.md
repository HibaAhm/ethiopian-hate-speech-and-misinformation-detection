# Dataset inventory

Phase 1.5 audit of the 12 local snapshots under `data/raw/huggingface/`. The files were read in place. Their bytes were not changed. This inventory is not a training approval, and it does not create a merged table.

Nine files are published gold splits and are already listed in `configs/datasets.yaml`. Three files are the Amharic hate-speech annotator releases. Those three are on disk and are not registry entries.

## File format

Every file is UTF-8, uses LF line endings, has no byte-order mark, and has no null bytes. The delimiter is tab. `csv` parsing found no row whose field count differs from the schema below.

| File | Bytes | Physical lines | Header | Fields | Data rows | SHA-256 |
| --- | ---: | ---: | --- | --- | ---: | --- |
| `data/raw/huggingface/afrisenti-amh/train.tsv` | 1,128,020 | 5,985 | yes | `tweet`, `label` | 5,984 | `70408ef3dc742039d23347fa8d8ef553a01de4624c67153259d8f5223de84fca` |
| `data/raw/huggingface/afrisenti-amh/validation.tsv` | 280,350 | 1,498 | yes | `tweet`, `label` | 1,497 | `b5b803b7591eb8b45710131f8ea263d369794ff5e681b327c5a605df01c796f8` |
| `data/raw/huggingface/afrisenti-amh/test.tsv` | 404,163 | 2,000 | yes | `tweet`, `label` | 1,999 | `a3b2425d20af63371c20dd8c5248ffec7317454a7bad513fa58e00de81669819` |
| `data/raw/huggingface/afrisenti-orm/train.tsv` | 1,264,447 | 11,764 | yes | `tweet`, `label` | 11,763 | `525aba756622bbb1885ee8a9522cc6e492bdd7f7cccca295671a5cf7e13b61f8` |
| `data/raw/huggingface/afrisenti-orm/validation.tsv` | 60,822 | 397 | yes | `tweet`, `label` | 396 | `241f34efdc5ef38b425dfe3e368458c459a0cbcec74476c4226f171e2f7ec42c` |
| `data/raw/huggingface/afrisenti-orm/test.tsv` | 389,243 | 2,097 | yes | `tweet`, `label` | 2,096 | `33d3c10bc2e1795ea6f14f1efda1033be687e5a4fb3124c73f89bc42dc378651` |
| `data/raw/huggingface/amharic-hate-speech/train.tsv` | 2,551,556 | 12,000 | no | `label`, `text` | 12,000 | `bccb82e9c777f04b3645e1de74c56520959e43ba782123c827805bbd42d3c6a5` |
| `data/raw/huggingface/amharic-hate-speech/validation.tsv` | 319,952 | 1,500 | no | `label`, `text` | 1,500 | `9d5767e0b52a876de1f87cd685e4a77cdf8564b463dbc547d202401680a61edf` |
| `data/raw/huggingface/amharic-hate-speech/test.tsv` | 322,517 | 1,501 | no | `label`, `text` | 1,501 | `245e88a99894e6687acfca686c6661ad87387fe7ca10750e85e42c72025c1fbb` |
| `data/raw/huggingface/amharic-hate-speech/annotators-train.tsv` | 3,060,115 | 12,000 | no | five fields, listed below | 12,000 | `7f3377a3e78c8e138a37d89c145026183bd2c16448a003a8937e5c5684a6a512` |
| `data/raw/huggingface/amharic-hate-speech/annotators-validation.tsv` | 383,414 | 1,500 | no | five fields, listed below | 1,500 | `5a1450bffeff93b2d83e3811db3efdf8bad48d0332fa4cf2ce4a5e3f500d4952` |
| `data/raw/huggingface/amharic-hate-speech/annotators-test.tsv` | 385,968 | 1,501 | no | five fields, listed below | 1,501 | `60897df4143063452f3cdd7e1f48d793dcd28c5a13da52034aec2d30223aa30c` |

The AfriSenti header row accounts for the extra physical line. The hate-speech gold files have no header. Their first field is a label on every row, and the only values are `hate`, `offensive`, and `normal`. The second field is the text.

Each annotator row has exactly five fields:

| Position | Content observed in every row |
| --- | --- |
| 1 | 19-digit numeric source id. All 15,001 ids are unique. |
| 2 | Annotator A label: `hate`, `offensive`, `normal`, or `unsure` |
| 3 | Annotator B label: `hate`, `offensive`, `normal`, or `unsure` |
| 4 | Gold label with a `__label__` prefix: `__label__hate`, `__label__offensive`, or `__label__normal` |
| 5 | Text |

Row order aligns the annotator files with the gold files. For train, validation, and test, every text matches and every gold label matches after the `__label__` prefix is removed.

## What each file contains

| Dataset | Language tag on the source | Task present | Task absent |
| --- | --- | --- | --- |
| `masakhane/afrisenti`, Amharic config | `am` | sentiment | hate speech, misinformation, code-switch |
| `masakhane/afrisenti`, Oromo config | `om` | sentiment | hate speech, misinformation, code-switch |
| `uhhlt/amharichatespeechranlp` | `am` | hate speech | sentiment, hate target, misinformation, code-switch |

The language tag is the dataset configuration. This inventory does not replace it with a detected language. Script counts are in `docs/dataset_quality_report.md`.

No file contains a collection timestamp, a post URL, an evidence URL, a sentiment label and a hate label on the same row, or a misinformation label.

## Proposed unified schema

This is a proposal for a later table. It has not been built. `text_normalized` stays null until preprocessing is reviewed. A missing task label stays null. The original label string stays in `original_label`.

| Field | Proposed meaning for these files |
| --- | --- |
| `record_id` | Project id derived from the dataset id, split, and row position. The 19-digit annotator source id is not this field. |
| `text_original` | Text cell as stored in the snapshot. |
| `text_normalized` | Null until a reviewed preprocessing step writes it. |
| `language` | `am` or `om`, copied from the dataset configuration. |
| `source_type` | `public_dataset` |
| `source_name` | `masakhane/afrisenti` or `uhhlt/amharichatespeechranlp` |
| `source_url` | Dataset card URL. These files have no per-post URL. |
| `collection_date` | Null. The snapshots have no collection timestamp. |
| `sentiment_label` | AfriSenti label, or null on a hate-speech row. |
| `hate_speech_label` | Mapped hate label, or null on an AfriSenti row. |
| `misinformation_label` | Null on every current row. |
| `evidence_url` | Null. No evidence URL is present. |
| `annotation_status` | `source_gold` for the nine gold files. |
| `dataset_id` | Local id such as `afrisenti-amh` or `amharic-hate-speech`. |
| `split` | `train`, `validation`, or `test`, preserving the published split. |
| `original_label` | Label string as stored: `negative`, `neutral`, `positive`, `hate`, `offensive`, or `normal`. |
| `original_label_field` | `label` |

Annotator rows stay in the annotator files. If a later table includes them, their status is `annotator_pair`, and annotator A, annotator B, and the prefixed gold string each keep their own column. `unsure` is an annotator value. It does not appear in the gold files, and this proposal does not map it to `hate`, `offensive`, or `none`.

Label mapping details are in `docs/label_mapping_report.md`. Source availability is in `docs/data_source_status.md`.
