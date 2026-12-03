# Misinformation label guidelines

These labels are a proposal. They are pending supervisor approval. Do not write them into `configs/labels.yaml` or into a data file until the supervisor accepts them.

The existing schema in `configs/labels.yaml` is a different list: `no_claim`, `unverified`, `misleading`, `supported`, and `not_applicable`. Both lists are documented so the difference is visible. Neither list has been applied to the Telegram messages.

## Proposed claim labels

| Label | Use it when | Do not use it when |
| --- | --- | --- |
| `supported` | A checkable claim agrees with the recorded evidence | The annotator believes the claim but no evidence URL was recorded |
| `contradicted` | The recorded evidence states the opposite of the checkable claim | The annotator dislikes the claim, or the claim is abusive, without contradicting evidence |
| `unverified` | The text contains a checkable claim and the search did not produce adequate evidence | The annotator wants a short way to say the claim is false |
| `not_checkable` | The text has no checkable proposition, or it is opinion, insult, slogan, or too incomplete to check | The annotator did not have time to search. That case stays `unverified` if a claim is present |

## Rules

1. `unverified` is not a false label. Reports must not count unverified rows as misinformation.
2. Do not add an intent label. The task does not decide whether the author meant to mislead.
3. Split claims out of the post. A row's `claim_text` is the proposition. `text_original` is the unchanged post.
4. `supported` and `contradicted` are invalid without `evidence_url`, `evidence_publisher`, `evidence_date`, and `evidence_summary`.
5. Two annotators label each claim independently. A disagreement goes to adjudication. The adjudicator writes a separate label. The two original labels stay.
6. Sentiment and hate-speech fields on the same row stay empty unless a separate task annotation filled them.
7. Do not invent a quote, a number, or a citation in the evidence summary. The summary says what the evidence page states and includes the URL.

## Relation to the current schema

If the supervisor keeps `configs/labels.yaml`, `no_claim` is the closest current label to `not_checkable`, and `misleading` has no one-to-one proposed label. `misleading` would need its own definition before anyone uses it. Until that decision, claim annotation does not start.
