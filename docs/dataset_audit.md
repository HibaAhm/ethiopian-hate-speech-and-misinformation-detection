# Public dataset audit

This file is generated from the local snapshots. It is not a training approval.

Status: `audited`. Training remains blocked.

Misinformation is not in these datasets. Code-switched text is not labeled.

| Dataset | Split | Language | Task | Kept | Missing text | Unknown label | Labels |
| --- | --- | --- | --- | --- | --- | --- | --- |
| afrisenti-amh | train | am | sentiment | 5984 | 0 | 0 | {'negative': 1548, 'neutral': 3104, 'positive': 1332} |
| afrisenti-amh | validation | am | sentiment | 1497 | 0 | 0 | {'neutral': 776, 'positive': 333, 'negative': 388} |
| afrisenti-amh | test | am | sentiment | 1999 | 0 | 0 | {'positive': 438, 'negative': 1337, 'neutral': 224} |
| afrisenti-orm | train | om | sentiment | 11763 | 0 | 0 | {'neutral': 4569, 'negative': 1929, 'positive': 5265} |
| afrisenti-orm | validation | om | sentiment | 396 | 0 | 0 | {'neutral': 125, 'negative': 117, 'positive': 154} |
| afrisenti-orm | test | om | sentiment | 2096 | 0 | 0 | {'neutral': 901, 'negative': 733, 'positive': 462} |
| amharic-hate-speech | train | am | hate_speech | 12000 | 0 | 0 | {'offensive': 2240, 'none': 4477, 'hate': 5283} |
| amharic-hate-speech | validation | am | hate_speech | 1500 | 0 | 0 | {'hate': 679, 'none': 542, 'offensive': 279} |
| amharic-hate-speech | test | am | hate_speech | 1501 | 0 | 0 | {'hate': 702, 'none': 535, 'offensive': 264} |

## Licenses

- afrisenti-amh: `cc-by-nc-sa-2.0`.
- afrisenti-orm: `cc-by-nc-sa-2.0`.
- amharic-hate-speech: `not-stated-on-dataset-card`. The dataset card has no SPDX license. Ayele et al. 2023 describe the release as permissive.

## Annotator agreement

Pooled Cohen's kappa: `0.4764917727181969`.
Agreement minimum: not set. Approver: not set.
- amharic-hate-speech train: kappa=0.4794696873521 pairs=12000
- amharic-hate-speech validation: kappa=0.46427529162601827 pairs=1500
- amharic-hate-speech test: kappa=0.46462555709289627 pairs=1501

## Not downloaded

- afrihate-amh-orm: The dataset card lists Amharic and Oromo files, and the card license is apache-2.0. An anonymous download of data/amh/train.tsv returned 401 because the data files are gated. No token was used and the files were not downloaded.

## Exact text overlap between splits

- afrisenti-amh: train_and_validation=0, train_and_test=0, validation_and_test=0
- afrisenti-orm: train_and_validation=0, train_and_test=0, validation_and_test=185
- amharic-hate-speech: train_and_validation=0, train_and_test=1, validation_and_test=0
