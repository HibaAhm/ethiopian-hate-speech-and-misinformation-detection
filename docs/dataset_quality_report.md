# Dataset quality report

Counts below come from the 12 snapshots listed in `docs/dataset_inventory.md`. Empty cells, duplicate text, and cross-split overlap use the stripped text field. No row was removed and no file was rewritten.

## Missing values

No gold file has an empty text cell or an empty label cell. No annotator file has an empty text, annotator label, gold label, or source id. There are no blank physical lines.

## Duplicates

A duplicate is an exact repeat of the stripped text inside one file. A conflict is one of those texts paired with more than one label. Cross-split overlap counts the same text in two published splits. The author splits were left unchanged.

| File | Extra duplicate rows | Distinct texts with conflicting labels |
| --- | ---: | ---: |
| AfriSenti Amharic train | 1 | 0 |
| AfriSenti Amharic validation | 0 | 0 |
| AfriSenti Amharic test | 0 | 0 |
| AfriSenti Oromo train | 0 | 0 |
| AfriSenti Oromo validation | 0 | 0 |
| AfriSenti Oromo test | 69 | 14 |
| Amharic hate-speech train | 4 | 2 |
| Amharic hate-speech validation | 0 | 0 |
| Amharic hate-speech test | 0 | 0 |
| Annotator train | 4 | gold file carries the labels |
| Annotator validation | 0 | gold file carries the labels |
| Annotator test | 0 | gold file carries the labels |

The annotator source ids have no duplicates. The four extra texts in the train annotator file match the four extra texts in the train gold file.

| Dataset | Train and validation | Train and test | Validation and test |
| --- | ---: | ---: | ---: |
| AfriSenti Amharic | 0 | 0 | 0 |
| AfriSenti Oromo | 0 | 0 | 185 |
| Amharic hate speech | 0 | 1 | 0 |

## Class distributions

Percentages are the count divided by the data rows in that file.

### AfriSenti Amharic sentiment

| Split | Rows | negative | neutral | positive |
| --- | ---: | ---: | ---: | ---: |
| train | 5,984 | 1,548 (25.87%) | 3,104 (51.87%) | 1,332 (22.26%) |
| validation | 1,497 | 388 (25.92%) | 776 (51.84%) | 333 (22.24%) |
| test | 1,999 | 1,337 (66.88%) | 224 (11.21%) | 438 (21.91%) |

Train and validation have the same balance. The test split is mostly `negative`.

### AfriSenti Oromo sentiment

| Split | Rows | negative | neutral | positive |
| --- | ---: | ---: | ---: | ---: |
| train | 11,763 | 1,929 (16.40%) | 4,569 (38.84%) | 5,265 (44.76%) |
| validation | 396 | 117 (29.55%) | 125 (31.57%) | 154 (38.89%) |
| test | 2,096 | 733 (34.97%) | 901 (42.99%) | 462 (22.04%) |

The test split has a higher share of `negative` and a lower share of `positive` than the train split. The validation split has 396 rows.

### Amharic hate speech, gold labels

| Split | Rows | hate | normal | offensive |
| --- | ---: | ---: | ---: | ---: |
| train | 12,000 | 5,283 (44.03%) | 4,477 (37.31%) | 2,240 (18.67%) |
| validation | 1,500 | 679 (45.27%) | 542 (36.13%) | 279 (18.60%) |
| test | 1,501 | 702 (46.77%) | 535 (35.64%) | 264 (17.59%) |

The three gold splits have similar shares. `offensive` is the smallest class in each one.

## Encoding

All 12 files decode as strict UTF-8. None contain U+FFFD, a byte-order mark, a null byte, or a CR byte. No text field fails Unicode NFC. Two Oromo files contain a zero-width character: 1 validation row and 6 test rows.

## Script counts

Script counts use the project's Ethiopic and Latin letter check. The result is a script mix, not a language id. Latin text in the Oromo files is the expected script for Afaan Oromoo. The same letters can also be English. This audit did not run a language identifier and did not relabel any row.

| File | Ethiopic | Latin | Mixed | Other |
| --- | ---: | ---: | ---: | ---: |
| AfriSenti Amharic train | 5,361 | 2 | 621 | 0 |
| AfriSenti Amharic validation | 1,338 | 0 | 159 | 0 |
| AfriSenti Amharic test | 629 | 0 | 1,370 | 0 |
| AfriSenti Oromo train | 0 | 11,763 | 0 | 0 |
| AfriSenti Oromo validation | 0 | 396 | 0 | 0 |
| AfriSenti Oromo test | 0 | 2,096 | 0 | 0 |
| Hate-speech train | 3,978 | 0 | 8,022 | 0 |
| Hate-speech validation | 510 | 0 | 990 | 0 |
| Hate-speech test | 500 | 0 | 1,001 | 0 |

The two Latin-only Amharic train rows are 5 and 3 characters long. They remain under the dataset language tag `am`.

In the hate-speech files, removing the literal `@USER` token turns many mixed rows into Ethiopic-only rows: 6,210 of 8,022 train, 758 of 990 validation, and 786 of 1,001 test. The remaining mixed rows still contain Latin letters besides that token. Those counts are not code-switch labels.

## Surface form

The published splits do not share one surface form. Counts are rows matching each pattern. The project normalizer used for the count is NFC, zero-width removal, and collapsed whitespace. It was not written back to the files.

| File | Double spaces | Changed by the current project normalizer | URL | `@mention` | `@USER` | Hashtag | HTML-like | Emoji |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| AfriSenti Amharic train | 1,460 | 1,467 | 0 | 0 | 0 | 0 | 5 | 197 |
| AfriSenti Amharic validation | 372 | 378 | 0 | 0 | 0 | 0 | 1 | 51 |
| AfriSenti Amharic test | 0 | 0 | 0 | 1,244 | 0 | 147 | 0 | 0 |
| AfriSenti Oromo train | 0 | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| AfriSenti Oromo validation | 0 | 1 | 0 | 138 | 0 | 68 | 2 | 40 |
| AfriSenti Oromo test | 364 | 380 | 1 | 548 | 0 | 470 | 11 | 251 |
| Hate-speech train | 0 | 0 | 0 | 7,133 | 7,131 | 884 | 4 | 0 |
| Hate-speech validation | 0 | 0 | 0 | 879 | 879 | 111 | 1 | 0 |
| Hate-speech test | 0 | 0 | 0 | 905 | 906 | 103 | 0 | 0 |

AfriSenti train files contain no `@mention` rows. The Amharic and Oromo test files contain hundreds. The hate-speech files already use `@USER` in place of most handles. One hate-speech test row contains `@USER` where a word character precedes `@`, so the `@USER` count is one higher than the general mention count.

`text_normalized` has not been written. Preprocessing stays closed until this audit is reviewed.

## Annotator agreement

Agreement can be calculated. Every annotator row has two labels, so there are 15,001 complete pairs. Cohen's kappa below was computed from those labels. No agreement minimum is set in the project.

| Split | Pairs | Identical labels | Percent agreement | Cohen's kappa | Pairs with both labels in hate, offensive, normal | Kappa on those pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| train | 12,000 | 7,990 | 66.58% | 0.4795 | 11,813 | 0.4906 |
| validation | 1,500 | 986 | 65.73% | 0.4643 | 1,476 | 0.4759 |
| test | 1,501 | 988 | 65.82% | 0.4646 | 1,475 | 0.4754 |

`unsure` appears only in the annotator columns: train 123 and 70, validation 14 and 10, test 17 and 11. Both annotators used `unsure` on 6 train rows and 2 test rows.

The gold label is a separate field. It matches both annotators on 7,798 train rows, 960 validation rows, and 963 test rows. It matches neither annotator on 504 train rows, 58 validation rows, and 66 test rows. On 192 train rows, 26 validation rows, and 25 test rows, the annotators agree with each other and the gold label differs.

## Quality points that affect an experiment

- AfriSenti Amharic and Oromo can be used as single-task sentiment sets. The test distributions differ from train, and the Oromo validation and test files share 185 texts.
- The Oromo test file has 14 texts with more than one sentiment label.
- The Amharic hate-speech gold files can be used as a single-task hate set. Train and test share 1 text, and train has 2 texts with more than one hate label.
- Sentiment rows have no hate label. Hate rows have no sentiment label. Filling either side would invent a label.
