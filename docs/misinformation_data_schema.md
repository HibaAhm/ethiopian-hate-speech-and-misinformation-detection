# Misinformation data schema

No file under `data/raw/misinformation/` contains claims yet. This is the schema to use when annotation starts. Do not backfill it from the benchmark labels.

`configs/labels.yaml` remains the current project schema. The `claim_label` values below are the pending set from `docs/misinformation_label_guidelines.md`.

| Field | Required | Meaning |
| --- | --- | --- |
| `record_id` | yes | Stable id for this claim row. Not a Telegram user id |
| `text_original` | yes | Unchanged source text |
| `claim_text` | yes | The checkable proposition, or empty when the label is `not_checkable` |
| `language` | yes | `am`, `om`, `en`, `mixed`, or `unknown`, chosen by a person |
| `source_name` | yes | Public channel or publisher name |
| `source_url` | yes | Public URL of the post or article |
| `source_date` | yes when the source has one | Publication time from the source |
| `collection_date` | yes | UTC time the source text was stored |
| `claim_label` | yes after annotation | One pending label: `supported`, `contradicted`, `unverified`, or `not_checkable` |
| `evidence_url` | required for `supported` and `contradicted` | Public evidence page |
| `evidence_publisher` | required for `supported` and `contradicted` | Publisher of that page |
| `evidence_date` | recorded when the page shows one | Date on the evidence page |
| `evidence_summary` | required for `supported` and `contradicted` | What that page states about the claim |
| `annotator_a` | yes | First independent label |
| `annotator_b` | yes | Second independent label |
| `adjudicated_label` | when the two labels differ | Adjudicator's label. It does not erase A or B |
| `annotation_status` | yes | `unannotated`, `independent`, or `adjudicated` |
| `sentiment_label` | no | Empty unless a separate sentiment pass labeled this row |
| `hate_speech_label` | no | Empty unless a separate hate-speech pass labeled this row |

A claim row is invalid when `claim_label` is `supported` or `contradicted` and any required evidence field is empty. `unverified` must not be counted as contradicted. Original benchmark rows are not converted into this schema by copying their sentiment or hate label into `claim_label`.
