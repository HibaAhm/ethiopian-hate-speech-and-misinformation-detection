# Annotation governance

This is the working procedure for labels this project adds. It does not replace the gold labels already published in AfriSenti or the Amharic hate-speech files. The supervisor has not set an agreement minimum and has not named an approver.

The label inventory is `configs/labels.yaml`. Sentiment, hate speech, and misinformation are separate. A sentiment label does not create a hate label or a misinformation label.

## Annotation guidelines

Annotators label the original text. A normalized copy may be shown beside it. The normalized copy is not the string that gets the label.

Language is `am`, `om`, `en`, `mixed`, or `unknown`. Script detection may be shown as a hint. The annotator decides the language. Latin script can be Afaan Oromoo, English, or both.

Sentiment is one of `negative`, `neutral`, or `positive`.

Hate speech is one of `none`, `offensive`, or `hate`. `none` requires hate target `none`. `offensive` and `hate` use one target: `ethnicity`, `religion`, `gender`, `politics`, `other`, or `unspecified` when the target is not clear. The current public hate-speech files have no target. Annotators do not invent one for those rows unless a new annotation round is opened.

Misinformation is one of `no_claim`, `unverified`, `misleading`, `supported`, or `not_applicable`. `unverified`, `misleading`, and `supported` need a note and an evidence URL. `no_claim` means the text was read and no checkable claim was found. A missing misinformation cell stays null. It is not stored as `no_claim`.

`unsure` is allowed on a new annotation sheet when the annotator cannot choose. It is not a sentiment class and not a hate class. The published hate-speech gold files do not use it.

## How disagreements are resolved

Two annotators label the same item independently.

If they choose the same task label, that label is the provisional gold for that task.

If they differ, or either one marks `unsure`, the item goes to adjudication. The adjudicator sees both labels and the original text, and writes a separate gold label. The two original labels stay on the row. Gold may match one annotator, or it may be a third value. The Amharic hate-speech files already show that pattern, and this procedure does not rewrite those gold values.

One task can be adjudicated while another task on the same text stays null.

No script, majority shortcut, or model output may replace adjudication.

## How agreement is calculated

Agreement is calculated per task on items both annotators labeled.

The primary figures are:

- Percent agreement: identical labels divided by paired rows.
- Cohen's kappa, computed from those pairs.

`unsure` stays in the primary kappa. A second kappa that drops pairs containing `unsure` may be reported next to it. The second figure does not replace the first.

The calculation uses the annotator columns. It does not use the gold column, and it does not copy a kappa from a paper.

Current published-file kappas are in `docs/hate_speech_agreement_analysis.md`. AfriSenti has no second annotator in the local files, so no sentiment kappa is calculated from those files.

## Agreement minimum

```yaml
agreement_minimum:
  metric: cohen_kappa
  value: null
  set_by: null
  set_on: null
```

`value` stays null until the supervisor writes a number. This document does not choose one.

## Training approver

```yaml
training_approver:
  name: null
  role: null
  approved_on: null
```

`name` stays null until the group designates the person. A passed validation report still requires that name in `approved_by`. Training stays blocked while it is empty.
