# Misinformation annotation workflow

Annotation has not started. No claim row exists. This is the procedure to follow after the supervisor approves the label set and the evidence-source list.

## Steps

1. Choose source text that the group is allowed to annotate. The current candidates are the 40 Telegram messages. They are not annotated yet.
2. Copy the original text into a new claim file under `data/raw/misinformation/`. Do not edit the Telegram JSONL or a benchmark TSV.
3. A coordinator splits the text into claim rows. A post with no checkable claim becomes one `not_checkable` row. This split is not a truth label.
4. Two annotators label each claim independently. They do not see each other's label. They use `docs/misinformation_label_guidelines.md` and `docs/misinformation_evidence_protocol.md`.
5. Each annotator records evidence fields for `supported` and `contradicted`. If they cannot find adequate evidence, the label is `unverified`.
6. Compare the two labels. Percent agreement and Cohen's kappa can be reported. `docs/annotation_governance.md` already says the agreement minimum is unset. Do not invent that minimum.
7. Where the labels differ, an adjudicator writes `adjudicated_label`. Annotator A and annotator B stay in the file.
8. Leave `sentiment_label` and `hate_speech_label` empty unless those tasks are annotated in their own pass.

## People

The repository does not name the annotators, the adjudicator, or the training approver. `docs/annotation_governance.md` keeps those fields null. This workflow does not fill them in.

## What not to do

- Do not label from memory without a recorded page.
- Do not use a model prediction as the gold label.
- Do not treat a hate-speech or negative sentiment label as a misinformation label.
- Do not start training from these rows. Training remains blocked by `src/ehsmd/training/gate.py` until a real validation report passes.
