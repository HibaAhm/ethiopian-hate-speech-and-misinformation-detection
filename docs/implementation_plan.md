# Implementation plan

Group 03 — Ethiopian Social Media Misinformation and Toxic Speech Detection Engine.

This plan sequences the work. Phase 0 and the phase-1 collection engine are in the repository. No crawl source is enabled. Public sentiment and hate-speech files are audited in `docs/dataset_audit.md`. That audit does not approve training. Do not fill in placeholder metrics, sample rows, or a model id.

## Current status

| Phase | Name | State |
| --- | --- | --- |
| 0 | Project scaffold | Committed |
| 1 | Permissions and collection | Engine implemented. Allowlists are empty. Live collection waits on permission. |
| 2 | Preprocessing | Only Unicode cleanup and script detection exist |
| 3 | Annotation | Schema validator exists; no guide and no labels |
| 4 | Dataset validation | Public sentiment and hate files audited. Report status is `audited`, not `passed`. Training stays blocked. |
| 5 | Training on Colab | Blocked |
| 6 | Evaluation | Helper exists; no project scores |
| 7 | Explainability | Interface exists; SHAP and LIME are not called |
| 8 | FastAPI and Streamlit | Shells exist; prediction returns unavailable |
| 9 | Reproducibility pack | Not started |

## Rules that apply to every phase

- Keep collection, preprocessing, annotation, training, evaluation, and serving in their own modules.
- Read adjustable values from `configs/` or `.env`.
- Do not overwrite `data/raw/`.
- Do not commit credentials, session files, raw posts, label files, or checkpoints.
- Do not write a metric, dataset size, or agreement value that a saved run did not produce.
- Do not set `training.enabled` to true before phase 4 has a real report.
- Add or update unit tests with the behavior introduced in that phase.
- GPU fitting happens in `notebooks/colab/`, not as the default local command.

## Target system

```mermaid
flowchart LR
  sources[Permitted public sources] --> raw[data/raw immutable]
  raw --> prep[Preprocessing]
  prep --> ann[Human annotation]
  ann --> val[Validation report]
  val --> gate[Training gate]
  gate --> colab[Colab fine-tune]
  colab --> eval[Held-out evaluation]
  eval --> explain[SHAP or LIME]
  eval --> api[FastAPI]
  api --> ui[Streamlit]
```

Three task heads, or three separate classifiers, will be decided in phase 5 from the validated label distribution. The tasks are not collapsed into one accuracy number.

Candidate encoders, to be compared rather than assumed best:

- `Davlan/afro-xlmr-base` — African-language adaptation of XLM-R, including Amharic and Oromo (Alabi et al., 2022).
- `castorini/afriberta_base` — AfriBERTa, pretrained on Amharic and Afaan Oromoo among other languages (Ogueji et al., 2021).
- `xlm-roberta-base` — general multilingual baseline.

A classical baseline, TF-IDF with a linear model from scikit-learn, is required before any transformer claim. Confirm the model card and license before downloading weights.

## Phase 0 — Scaffold

Delivered in this repository.

- Directory layout, requirements, and gitignore rules for data, weights, secrets, and sessions.
- Config for paths, labels, an empty dataset registry, and `models.selected: null`.
- Guards so Telegram and web collection refuse to run without an allowlist.
- `raw_output_path` so an existing raw file cannot be replaced.
- Annotation validator for the proposed schema.
- Training gate that reads a validation report and stays closed.
- API and Streamlit shells that do not invent a prediction.
- Unit tests for the behavior above.

Acceptance: `pytest` passes, `/predict` returns 503, and `configs/datasets.yaml` contains no invented dataset.

Suggested commit, to be made manually:

```text
chore: add the phase-0 project scaffold

Separate collection, annotation, training, and serving, and keep
training blocked until a real validation report exists.
```

## Phase 1 — Permissions and collection

Goal: store permitted public text in `data/raw/` without changing those files later.

The collection engine is in `src/ehsmd/collection/`. How to run it is in `docs/collection_guide.md`. The committed allowlists are empty, so a live run still waits on permission:

1. List candidate sources: public Telegram channels and public web pages. Record why each source is in scope.
2. Complete the university ethics or supervisor review the department requires.
3. Read the source terms of use. Honor `robots.txt` for web sources.
4. Put approved Telegram channels in `collection.telegram_allowlist` and approved hostnames in `collection.web_domain_allowlist`.
5. Fill `TELEGRAM_API_ID` and `TELEGRAM_API_HASH` only in `.env`.

The engine appends JSONL and CSV under `data/raw/telegram/`, `data/raw/news/`, and `data/raw/social_media/`. It does not rewrite existing lines. News pages use BeautifulSoup. Social comments run only through a registered official API client. Tests use synthetic text and do not call the network.

Do not scrape private chats, stories that require a login beyond the approved API, or any source that failed the review.

Acceptance for a later live run:

- A raw file exists locally, is listed in `configs/datasets.yaml` with a computed sha256, and is not tracked by Git.
- Running collection twice does not change the original lines.
- An empty allowlist still raises the existing errors.

Acceptance for this implementation: `pytest` passes, and the three dry-run commands exit with code 2 while no source is configured.

Suggested commit:

```text
feat: collect permitted public posts into immutable raw files

Store allowlisted Telegram and web text outside Git and refuse to
overwrite originals or read unapproved sources.
```

## Phase 2 — Preprocessing

Goal: produce reviewable clean text without deciding labels.

Build on `src/ehsmd/preprocessing/text.py`:

- Write `data/interim/` copies. Never open a raw file for writing.
- Keep a map from `text_id` back to the raw record id.
- Normalize with the current NFC and whitespace rules. Keep Ethiopic punctuation.
- Add optional steps behind config flags, default off until inspected: Latin lowercasing, URL and mention placeholders, and repeated-character squeezing.
- Record `script` as `ethiopic`, `latin`, `mixed`, or `other`. Do not map `latin` to Afaan Oromoo automatically. Oromo and English share that script; code-switching inside Latin text is an annotation decision.
- Deduplicate exact cleaned strings and record near-duplicates for the later split audit. A simple character or token overlap report is enough to start. Do not drop near-duplicates silently.
- Tests on short strings built for the test, including Ethiopic, Qubee, mixed script, URLs, and empty input.

Acceptance: a processed file can be rebuilt from raw, the raw checksum is unchanged, and each row has `text_id` plus a script label.

Suggested commit:

```text
feat: normalize text into interim files without altering raw data

Detect Ethiopic, Latin, and mixed script, and keep language tagging
for annotation rather than guessing Oromo versus English.
```

## Phase 3 — Annotation

Goal: a locked guide and human labels that the schema accepts.

1. Review `configs/labels.yaml` with the supervisor. Change it before labeling, not after.
2. Write `docs/annotation_guidelines.md` with decisions for:
   - Sentiment of sarcasm and news framing.
   - The boundary between `offensive` and `hate`, with the target categories.
   - What counts as a checkable claim versus opinion, prayer, or greeting.
   - `unverified` versus `misleading` or `supported`, and what a note must contain.
   - Code-switched posts: tag `mixed` when more than one language is present, and say which span drove the label.
   - Posts the annotator should skip or mark `unknown` / `not_applicable`.
3. Give each annotator an opaque id such as `ann01`.
4. Double-annotate a shared subset before the rest of the data. Store labels in `data/annotated/` as JSONL validated by `validate_record`.
5. Add a batch checker that reports invalid rows and does not "fix" them automatically.

Protect annotators: agree on session length, a way to skip distressing posts, and who to contact in the group. Do not put examples of slurs in the repository if a private guideline file is enough.

Acceptance: every stored record passes `validate_record`, claim labels have notes, and the guideline file is the one the annotators used.

Suggested commit:

```text
feat: validate annotation records against the locked label schema

Add the guideline and batch checks for sentiment, hate speech,
and misinformation screening labels.
```

The commit must not add the annotated JSONL. Those files stay gitignored.

## Phase 4 — Dataset validation

Goal: the written evidence that training is allowed to start. This phase still does not train.

Produce `data/validation/report.json` with a script, not by editing the status field manually. The gate in `src/ehsmd/training/gate.py` requires:

- `status`: `passed` only if the checks below succeeded.
- `annotation_complete`: true only when the agreed sample is fully labeled.
- `dataset_id`: an id that also exists in `configs/datasets.yaml`.
- `approved_by`: the supervisor or the process the group agreed.
- `agreement.metric`, `agreement.value`, and `agreement.minimum`. The minimum is chosen with the supervisor and written into config before this phase. The script compares the computed value with that minimum. It does not invent either number.
- `label_audit.invalid_records` and `label_audit.missing_labels` must be 0.
- `split_audit.leakage_checked` is true only after a documented check that duplicate and near-duplicate posts do not cross train and test.

Also record, in the same report or a sidecar that contains no post text:

- Label counts per task and per language.
- How the train, validation, and test splits were built.
- The raw-file sha256 values the labels refer to.

Recommended agreement measure: Cohen's kappa for a double-annotated subset on each task, or Krippendorff's alpha if more than two annotators label the same items. Report the three tasks separately.

Split rule to implement and test: group near-duplicates into one bucket and assign the whole bucket to a single split.

Acceptance: `training_is_allowed` is true for that report on the machine that holds the data. `training.enabled` can stay false until phase 5 is ready to run. The report is gitignored because it sits under `data/validation/`. A text-free summary may be force-added later only if the supervisor wants it in Git and it contains no posts or personal data.

Suggested commit:

```text
feat: audit labels and block leakage before any training

Compute agreement and split checks into a validation report that
the training gate can read.
```

## Phase 5 — Training

Goal: fit baselines and one transformer setup on Colab, only after phase 4 passes.

Local or Colab entry point must call `assert_can_train` before constructing a model. If the gate raises `TrainingBlocked`, the notebook stops.

Order:

1. Set `training.enabled` to true in the Colab copy of the config, or override it in a local untracked config. Keep the seed at the configured value.
2. Classical baselines per task: word and character TF-IDF, then logistic regression or a linear SVM. Fit on the training split only.
3. Choose one encoder from the candidate list after a small development-set comparison. Do not tune on the test split.
4. Fine-tune with Hugging Face Transformers. Decide from the label counts whether to use one shared encoder with three heads or three separate models. Document the choice.
5. Save the checkpoint, tokenizer, label map, package versions, data checksums, and config under `models/` or Google Drive.
6. Set `models.selected` to the id that was actually saved. Do not point it at a hub model that was not fine-tuned if the serving code expects local weights. The config note must say which one it is.

Handle imbalance with the metric and with class weights or sampling chosen on the development split. Amharic and Afaan Oromoo may need different maximum sequence lengths; record the length that was used.

Code-switched rows stay in the data. Evaluate them as their own slice in phase 6 rather than dropping them.

Acceptance: a checkpoint exists outside Git, the notebook refuses to run when the report is removed, and no test label was used to pick the model.

Suggested commit:

```text
feat: add Colab training that honors the validation gate

Fit the classical baseline and the selected encoder only after
annotation and dataset validation pass.
```

Notebook outputs that contain posts or metrics from private data should not be committed. Commit the notebook source. Store run logs outside Git.

## Phase 6 — Evaluation

Goal: an honest report per task on the untouched test split.

Use `src/ehsmd/evaluation/` to write files under `evaluation/reports/` and figures under `evaluation/figures/`. Both paths are gitignored.

For each task report:

- Macro-F1, per-class precision, recall, and support.
- A confusion matrix.
- Slices for `am`, `om`, and `mixed` when the test slice has enough items to interpret. State the support. Do not hide a tiny slice inside a single average.
- The classical baseline beside the transformer, on the same split.
- An error sample reviewed by a person, stored outside Git if it contains post text.

Misinformation scores are screening quality against the human labels. They are not a claim that the model fact-checked the web.

Do not average sentiment, hate speech, and misinformation into one headline score.

Acceptance: another person can match the report from the checkpoint, the test file checksum, and the notebook. If a number cannot be traced to that run, it does not go in the report or the slides.

Suggested commit:

```text
feat: write held-out evaluation reports by task and language

Save per-class scores and language slices from the selected
checkpoint without pooling the three tasks into one number.
```

If the report files stay gitignored, the commit adds the evaluation code and a short `evaluation/README.md` note that points to how the local report was produced. Do not paste unverified scores into the README.

## Phase 7 — Explainability

Goal: inspect a small set of predictions with SHAP or LIME.

Implement `explain_prediction` so it:

- Loads only `models.selected`.
- Refuses when the training gate would refuse, or when the checkpoint file is missing.
- Writes plots or token tables under `explainability/outputs/`, which Git ignores.
- Uses a sample drawn from the development split, not a hunt through the test split for friendly examples.

Limits to document in the output:

- Subword tokens are a weak unit for Ge'ez syllables and for code-switched lines.
- Highlights are not a translation and not evidence that a claim is false.
- A human should look at every example the report quotes.

Acceptance: the function still raises `ExplainabilityUnavailable` when no checkpoint is registered, and a local smoke run on a development example produces a file outside Git.

Suggested commit:

```text
feat: explain development-set predictions with SHAP or LIME

Load only a registered checkpoint and keep explanation artifacts
outside Git.
```

## Phase 8 — Demo

Goal: the API and Streamlit app serve the checkpoint from phase 5, or keep refusing if it is absent.

- `POST /predict` accepts `text`, `task`, and an optional language tag.
- Response fields: task, label, and the labels the model can emit. Add a confidence only if the model actually exposes one. Include the model id and a short limitation string.
- Unknown tasks stay errors. Empty text stays HTTP 422.
- Streamlit calls the same library function as the API so the two cannot drift.
- The UI states the language coverage and that misinformation output is a screen against the annotation schema, not a verdict.
- Tests: 503 or the library error when the checkpoint is missing; a fixed toy forward pass only if it does not require the real weights. Do not snapshot a fake probability.

Acceptance: with the checkpoint present, one request per task returns a label in the configured set. With the checkpoint removed, the demo fails clearly.

Suggested commit:

```text
feat: serve the validated checkpoint from FastAPI and Streamlit

Return a label only when the registered model file is present, and
keep the unavailable response when it is not.
```

## Phase 9 — Reproducibility pack

Goal: a reviewer can see what was run without access to secrets.

Add a short `docs/reproducibility.md` that lists:

- Python and package versions used on Colab.
- Dataset ids and checksums, not the posts.
- The validation report's agreement metric and the split rule.
- The selected model id, seed, and where the weights are stored.
- Commands for tests, the API, and Streamlit.

Update `README.md` so the run instructions match the demo that was actually built.

Suggested commit:

```text
docs: record how to reproduce the approved data, training, and demo

Point reviewers at checksums, the Colab runtime, and local commands
without committing data or credentials.
```

## Risks

| Risk | What to do |
| --- | --- |
| No ethics approval or unclear site terms | Stop collection. Do not switch to an unlisted source to fill the quota. |
| Too little labeled data in one language | Report that language separately. Do not borrow scores from the other language. |
| Latin text labeled as Oromo when it is English, or the reverse | Keep script detection and language tags separate. Review the `latin` slice. |
| Hate and offensive labels disagree | Revise examples in the guideline and re-label the disagreement set before training. |
| Near-duplicate posts in train and test | The phase-4 leakage check is mandatory. The gate stays shut if it was not done. |
| Misinformation labels without sources | The schema already rejects those rows. Do not relax that rule to raise a score. |
| Colab session loss | Checkpoints and raw data live on Drive or another disk outside the notebook session. |
| Explanation highlights over-read in the write-up | Quote them as model-debugging aids and include the language limitation. |

## Work that stays out of the repository

- `.env`, Telethon session files, and any username map.
- `data/raw/`, interim, processed, annotated, and split files.
- `data/validation/report.json`, unless a later text-free summary is explicitly approved.
- `models/` weights.
- `evaluation/reports/`, `evaluation/figures/`, and `explainability/outputs/`.
- Notebook cell outputs that contain posts or unpublished scores.

## Definition of done

The project is done when phases 1 through 9 meet their acceptance checks, `pytest` passes, the demo serves the same checkpoint the evaluation report describes, and every reported number can be traced to that run.
