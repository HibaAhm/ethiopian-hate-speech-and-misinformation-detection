# English dataset acquisition

Checked on 1 December 2026. None of these datasets was downloaded. The structured record is `data/source_registry/investigated_datasets.csv`. Counts and licenses below are the ones printed on the pages that were read. They are not local file counts.

These sets can support an English baseline only after the group accepts the license. They do not replace Amharic or Afaan Oromoo data, and they are not Ethiopian social media.

## Sentiment

| Dataset | What was read | Decision |
| --- | --- | --- |
| [TweetEval sentiment](https://huggingface.co/datasets/cardiffnlp/tweet_eval) | Train 45,615, validation 2,000, test 12,284. The sentiment subset is CC BY 3.0. The collection license is unknown. Twitter terms apply. | Suitable as English tweet sentiment. Not downloaded. |
| [SST-2](https://huggingface.co/datasets/stanfordnlp/sst2) | Train 67,349, validation 872, test 1,821. License on the card is unknown. Test labels are hidden. Movie-review sentences. | Do not download until a license is identified. |

## Hate speech and toxic speech

| Dataset | What was read | Decision |
| --- | --- | --- |
| TweetEval hate | Train 9,000, validation 1,000, test 2,970. The card says this subset needs permission. | Do not download. |
| TweetEval offensive | Train 11,916, validation 1,324, test 860. License undefined on the card. | Not downloaded. |
| [HateXplain](https://huggingface.co/datasets/Hate-speech-CNERG/hatexplain) | CC BY 4.0. Splits 15,383 / 1,922 / 1,924. Labels are hatespeech, normal, and offensive, with targets. The card also says 9,055 Twitter posts and 11,093 Gab posts. Those two totals were not reconciled. | Usable English benchmark after a license check. Not downloaded. |
| [Civil Comments](https://huggingface.co/datasets/google/civil_comments) | CC0 1.0. Train 1,804,874, validation 97,320, test 97,320. Toxicity scores on English news comments. | A large toxicity resource. Domain is not Ethiopian social media. Not downloaded. |

## Misinformation claim classification

| Dataset | What was read | Decision |
| --- | --- | --- |
| [FEVER](https://huggingface.co/datasets/EleutherAI/fever) | The card summary says 185,445 claims with Supported, Refuted, and NotEnoughInfo. The card's split sizes are larger. License follows Wikipedia terms, or CC BY-SA 3.0 where those terms are unavailable. | English Wikipedia claims, not Ethiopian claims. Not downloaded, so the split mismatch was not resolved. |
| [LIAR](https://aclanthology.org/P17-2067/) | Wang 2017: 12,836 PolitiFact statements, split 10,269 / 1,284 / 1,283. No SPDX license was found. The Hugging Face loader script is no longer supported. | English political statements. Not downloaded. |

No English file was added under `data/raw/`.
