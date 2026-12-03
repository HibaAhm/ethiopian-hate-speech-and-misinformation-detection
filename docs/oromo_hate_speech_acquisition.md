# Afaan Oromoo hate-speech acquisition

Checked on 1 December 2026. No Afaan Oromoo hate-speech file was downloaded. Amharic hate-speech labels in `uhhlt/amharichatespeechranlp` are not Oromo labels and were not copied across.

## AfriHate, Oromo split

- Source: [afrihate/afrihate](https://huggingface.co/datasets/afrihate/afrihate), paper [arXiv:2501.08284](https://arxiv.org/pdf/2501.08284)
- Language: Oromo (`orm`), Latin script
- Labels: hate, abusive, or normal. Hateful tweets also have a target such as ethnicity, politics, gender, disability, religion, or other.
- License on the dataset card: Apache-2.0
- Access: gated. An earlier anonymous download of `data/amh/train.tsv` returned 401. No token was used. The Oromo files were not requested in this pass.
- Size: the paper text extracted here does not give the Oromo total. It does say each language test set includes at least 100 hate, 100 abusive, and 100 normal instances. That is a minimum, not the corpus size.

## Ababu and Woldeyohannis 2022

- Source: [2022.lrec-1.712](https://aclanthology.org/2022.lrec-1.712/)
- Language: Afaan Oromoo Facebook posts and comments, collected 20 January 2021 to 20 May 2021
- Records: 12,812. Table 4 in the paper gives 6,636 hate and 6,176 free.
- Labels: gender, religion, race, and offensive, each split into hate and free. The paper also describes merging those into two classes. Three annotators labeled each area and kept the majority label.
- License: the paper is CC BY-NC 4.0. A dataset license is not stated.
- Access: Tonja et al., [arXiv:2303.14406](https://arxiv.org/pdf/2303.14406), record this dataset as not publicly accessible. It was not downloaded.

## What this means

The public route that matches the project task is the gated AfriHate Oromo split, after the group decides whether to request access. The 2022 Facebook collection is documented but not available here. Neither source was turned into local rows.
