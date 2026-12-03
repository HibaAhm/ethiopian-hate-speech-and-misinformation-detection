# Amharic sentiment investigation

This note checks the AfriSenti Amharic test label balance. The test file was not rebalanced, relabeled, or rewritten.

Source files:

- `data/raw/huggingface/afrisenti-amh/train.tsv`
- `data/raw/huggingface/afrisenti-amh/validation.tsv`
- `data/raw/huggingface/afrisenti-amh/test.tsv`

Record ids in this note are `{dataset}:{split}:{index}`. `index` is the zero-based data-row position after the header.

## Label mapping

Each file has a header, `tweet` then `label`. Every label is one of `negative`, `neutral`, or `positive`. No label cell contains tweet text, so the columns are not swapped.

| Split | Rows | negative | neutral | positive |
| --- | ---: | ---: | ---: | ---: |
| train | 5,984 | 1,548 (25.87%) | 3,104 (51.87%) | 1,332 (22.26%) |
| validation | 1,497 | 388 (25.92%) | 776 (51.84%) | 333 (22.24%) |
| test | 1,999 | 1,337 (66.88%) | 224 (11.21%) | 438 (21.91%) |

Train and validation match each other. The test share of `negative` is 66.88%.

## Duplicates and split overlap

Exact stripped text does not overlap across the three splits: train/validation 0, train/test 0, validation/test 0. The test distribution is not produced by copies of training or validation rows.

Train has one repeated text, with the same label on both rows: `afrisenti-amh:train:862` and `afrisenti-amh:train:1533`, both `negative`. Validation and test have no repeated text. The repeated train row was left in place.

## Where the test shift appears

The test file is not the same surface form as train. Train and validation have no `@` character. Test has 1,245 rows containing `@` and 754 rows without it. The earlier mention-token count was 1,244. The one-row gap is an `@` that is not a handle token.

The negative share is high on both sides of that split:

| Test subset | Rows | negative | neutral | positive |
| --- | ---: | ---: | ---: | ---: |
| No `@` | 754 | 428 (56.76%) | 115 (15.25%) | 211 (27.98%) |
| Contains `@` | 1,245 | 909 (73.01%) | 109 (8.76%) | 227 (18.23%) |
| Ethiopic only | 629 | 348 (55.33%) | 98 (15.58%) | 183 (29.09%) |
| Mixed script | 1,370 | 989 (72.19%) | 126 (9.20%) | 255 (18.61%) |

Train Ethiopic-only rows are 25.97% negative (1,392 of 5,361). Train mixed-script rows are 25.12% negative (156 of 621). The test shift is present in the Ethiopic-only rows, and it is larger in the mixed-script and `@` rows.

Rows containing `#` are 65.79% negative (100 of 152). Rows without `#` are 66.97% negative (1,237 of 1,847). Hashtags do not account for the shift. The test file has no emoji. Train has 197 emoji rows.

Length also differs, and it does not look like a swapped column. Train median length is 71 characters. Test median length is 85. Test `negative` rows have median 91. Test `neutral` rows have median 61.

## Conclusion

The 66.88% test figure is the published label distribution. It is not a mapping error, a column swap, or leakage of the same texts into the test file. Mentions and mixed script are more common in test, and those rows are more often `negative`, but the Ethiopic-only test rows are still 55.33% negative. The original test set stays as published. Any later score should state that train and test do not share the same label balance.
