# Label mapping report

The labels below are the values present in the 12 snapshots. No other label string occurred. A task that a file does not label stays null. Original strings are kept in `original_label`.

The project label names come from `configs/labels.yaml`. This report records the mapping. It does not write a mapped table and it does not approve training.

## AfriSenti sentiment

Both the Amharic and Oromo files use the same three strings. The header column is `label`. The text column is `tweet`.

| Original label | `sentiment_label` | `hate_speech_label` | `misinformation_label` |
| --- | --- | --- | --- |
| `negative` | `negative` | null | null |
| `neutral` | `neutral` | null | null |
| `positive` | `positive` | null | null |

Observed counts:

| Split | `negative` | `neutral` | `positive` |
| --- | ---: | ---: | ---: |
| Amharic train | 1,548 | 3,104 | 1,332 |
| Amharic validation | 388 | 776 | 333 |
| Amharic test | 1,337 | 224 | 438 |
| Oromo train | 1,929 | 4,569 | 5,265 |
| Oromo validation | 117 | 125 | 154 |
| Oromo test | 733 | 901 | 462 |

The total is 5,984 + 1,497 + 1,999 = 9,480 Amharic rows and 11,763 + 396 + 2,096 = 14,255 Oromo rows. Every one of those rows has one of the three sentiment strings.

## Amharic hate speech, gold files

The gold files have no header and no `__label__` prefix. The first field is the original label.

| Original label | Rows | `hate_speech_label` | `sentiment_label` | `misinformation_label` | `original_label` |
| --- | ---: | --- | --- | --- | --- |
| `hate` | 6,664 | `hate` | null | null | `hate` |
| `offensive` | 2,783 | `offensive` | null | null | `offensive` |
| `normal` | 5,554 | `none` | null | null | `normal` |

Split counts are train 5,283 / 2,240 / 4,477, validation 679 / 279 / 542, and test 702 / 264 / 535, in the order `hate`, `offensive`, `normal`. The sum is 15,001 gold rows. `normal` is the source word. The project name for that class is `none`. Both are retained.

These files have no hate-target label. A target must stay absent until a real annotation supplies one.

## Annotator labels

Annotator A and annotator B use four strings. The gold field in the same file uses a prefix. After `__label__` is removed, that field matches the gold file on all 15,001 rows.

| Column | Values found |
| --- | --- |
| Annotator A and annotator B | `hate`, `offensive`, `normal`, `unsure` |
| Prefixed gold field | `__label__hate`, `__label__offensive`, `__label__normal` |

| Split | Annotator A `hate` / `offensive` / `normal` / `unsure` | Annotator B `hate` / `offensive` / `normal` / `unsure` |
| --- | --- | --- |
| train | 5,352 / 2,682 / 3,843 / 123 | 5,237 / 1,897 / 4,796 / 70 |
| validation | 703 / 332 / 451 / 14 | 659 / 230 / 601 / 10 |
| test | 713 / 321 / 450 / 17 | 661 / 231 / 598 / 11 |

`unsure` has no project hate label. It stays on the annotator columns. It is not copied into `hate_speech_label`.

Agreement between the two annotators can be calculated because every row has both labels. The figures are in `docs/dataset_quality_report.md`. The gold label is not defined here as "whichever annotator label is present." On 504 train rows the gold string matches neither annotator.

## Fields that stay null

| Field | AfriSenti rows | Hate-speech gold rows |
| --- | --- | --- |
| `sentiment_label` | original sentiment string | null |
| `hate_speech_label` | null | `hate`, `offensive`, or `none` |
| `misinformation_label` | null | null |
| `evidence_url` | null | null |
| `collection_date` | null | null |
| `text_normalized` | null until preprocessing is reviewed | null until preprocessing is reviewed |

No code-switch label exists in these files. A mixed Ethiopic and Latin script count is not a `mixed` language label.
