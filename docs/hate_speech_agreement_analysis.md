# Amharic hate-speech agreement analysis

Annotator labels and gold labels were read from the three `annotators-*.tsv` files. No gold label was changed. The gold files and the annotator files stay as stored.

Cohen's kappa was computed from the two annotator columns. `unsure` is included.

| Split | Pairs | Percent agreement | Cohen's kappa | Kappa excluding pairs that use `unsure` |
| --- | ---: | ---: | ---: | ---: |
| train | 12,000 | 66.58% | 0.4795 | 0.4906 |
| validation | 1,500 | 65.73% | 0.4643 | 0.4759 |
| test | 1,501 | 65.82% | 0.4646 | 0.4754 |

These values mean the annotators agree beyond chance, and a large share of pairs still differ. No minimum kappa has been approved. The numbers do not authorize training.

## Where the annotators differ

Counts are unordered pairs. `hate|normal` means one annotator chose `hate` and the other chose `normal`.

| Pair | Train | Validation | Test |
| --- | ---: | ---: | ---: |
| hate and normal | 1,769 | 212 | 228 |
| hate and offensive | 1,323 | 180 | 169 |
| normal and offensive | 737 | 98 | 92 |
| hate and unsure | 87 | 8 | 11 |
| normal and unsure | 59 | 10 | 10 |
| offensive and unsure | 35 | 6 | 3 |
| All disagreements | 4,010 | 514 | 513 |

The largest disagreement is between `hate` and `normal`, not between the neighboring labels `hate` and `offensive`. That pattern is the same in train, validation, and test. `unsure` is real and small.

Train matrix, rows annotator A and columns annotator B:

| A \ B | hate | offensive | normal | unsure |
| --- | ---: | ---: | ---: | ---: |
| hate | 3,705 | 458 | 1,164 | 25 |
| offensive | 865 | 1,242 | 563 | 12 |
| normal | 605 | 174 | 3,037 | 27 |
| unsure | 62 | 23 | 32 | 6 |

Validation:

| A \ B | hate | offensive | normal | unsure |
| --- | ---: | ---: | ---: | ---: |
| hate | 481 | 67 | 151 | 4 |
| offensive | 113 | 139 | 77 | 3 |
| normal | 61 | 21 | 366 | 3 |
| unsure | 4 | 3 | 7 | 0 |

Test:

| A \ B | hate | offensive | normal | unsure |
| --- | ---: | ---: | ---: | ---: |
| hate | 483 | 63 | 163 | 4 |
| offensive | 106 | 144 | 71 | 0 |
| normal | 65 | 21 | 359 | 5 |
| unsure | 7 | 3 | 5 | 2 |

## What the gold label does when the annotators differ

The gold field is a third value. It is not defined as "copy annotator A" or "copy annotator B". On `hate|normal` train disagreements, gold is `normal` for 883 rows, `hate` for 814, and `offensive` for 72. Validation is 110 `normal`, 95 `hate`, and 7 `offensive`. Test is 102 `normal`, 113 `hate`, and 13 `offensive`.

Gold also takes a label that neither annotator chose. Across all disagreement types, that happens on the rows already counted in `docs/dataset_quality_report.md`: 504 train, 58 validation, and 66 test.

## What is preserved

Each annotator file keeps annotator A, annotator B, and the prefixed gold string. The gold TSV keeps `hate`, `offensive`, and `normal` without the prefix. `normal` maps to the project label `none` only in a future derived table. `original_label` keeps `normal`. `unsure` stays on the annotator columns and is not mapped to `hate`, `offensive`, or `none`.

Changing a gold label requires an approved adjudication. This analysis does not adjudicate.
