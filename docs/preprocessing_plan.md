# Preprocessing plan

This plan is for a later derived table. It does not authorize that table yet. The 12 original snapshots stay byte-for-byte. `text_original` is the snapshot text. `text_normalized` is a new field. Sentiment, hate speech, and misinformation stay in separate columns. Independent datasets are not merged.

The current helper in `src/ehsmd/preprocessing/text.py` only applies NFC, removes zero-width characters, and collapses whitespace. Ethiopic punctuation stays. Latin text is not lowercased. This plan keeps that helper as the first step and adds the rules below only after review.

## Unicode and encoding

- Read every snapshot as strict UTF-8.
- Reject a file that does not decode, and record the byte offset. Do not insert U+FFFD and continue.
- Normalize to NFC in `text_normalized`.
- Remove U+200B, U+200C, U+200D, and U+FEFF from `text_normalized`.
- Collapse whitespace and trim the normalized field.
- Count rows that still contain a zero-width character or a non-NFC form before the step runs. The Phase 1.5 counts are the baseline.

## Amharic

Amharic text is Ethiopic. It has no case to fold.

- Keep Ethiopic punctuation, including `።`, `፣`, `፤`, `፥`, `፦`, and the word separator `፡`.
- Do not stem, and do not delete function words in this version.
- Do not delete negation morphology. Forms built with `አል` and `ም`, and other negative fidäl sequences, stay in `text_normalized`. A stopword list is out of scope until a reviewed lexicon exists.
- Leave repeated Ethiopic letters as written. A laughter or emphasis collapse is a separate experiment, not this step.

## Afaan Oromoo Qubee

Qubee is Latin. Vowel length and the glottal sign are meaningful.

- Do not lowercase in the default normalized field. A lowercase ablation has to be a separate configured run.
- Keep the apostrophe and the glottal sign. Do not strip them as punctuation.
- Keep a doubled vowel that marks length: `aa`, `ee`, `ii`, `oo`, `uu`. The repeated-character rule must not reduce a double vowel to one vowel.
- A run of three or more identical Latin letters may be shortened to two in `text_normalized` only. That catches elongation such as `ooo` without changing the Qubee length mark.
- Do not delete negation words such as `hin` or `miti`. The exact particle list has to be reviewed before any particle filter exists. Until that review, no Oromo word list is removed.

## URLs, emoji, punctuation, and social-media noise

These edits apply only to `text_normalized`.

| Pattern | Proposed handling |
| --- | --- |
| URL or `www.` | Replace with the token `URL` |
| `@handle` | Replace with `@USER`. An existing `@USER` stays `@USER` |
| Hashtag | Keep the hashtag text. Do not delete it in this version |
| Emoji | Keep the emoji. Sentiment can depend on it. Removal is an ablation |
| Repeated ASCII punctuation (`!!!`, `???`) | Collapse each run to one character |
| Leading `RT` | Remove that prefix from the normalized field |
| Extra spaces and zero-width marks | Handled by the Unicode step |

AfriSenti train has no `@handle` rows, and the Amharic and Oromo test files do. The `@USER` replacement makes the normalized test surface closer to a handle-stripped train file. It does not change the stored test labels or the original test text.

## Code-switching

`script_mix` is a separate field with the existing detector values `ethiopic`, `latin`, `mixed`, and `other`. It is computed from `text_original` after the Unicode step, and it is not a language label.

`code_switch` stays null. A human label can later set it to true or false. Mixed script, an `@USER` token, or Latin letters inside Amharic text do not fill `code_switch`.

## Tests that the original text is never overwritten

These tests are part of the implementation that follows this plan. They are not a reason to edit the snapshots now.

- Hash each of the 12 files before and after a preparation run. The hashes must match the inventory.
- `normalize_text` returns a new string and does not mutate its input.
- The writer for a derived JSONL refuses an existing output path, as `write_jsonl` already does for mapped files.
- A fixture with a doubled Qubee vowel, an Ethiopic full stop, and a negation particle checks that those characters remain in `text_normalized`.
- A fixture with a URL and an `@handle` checks that only the normalized field changes.
- A row with both Ethiopic and Latin letters gets `script_mix=mixed` and `code_switch=null`.

## Readiness

Preparation of a derived table can start after the unresolved decisions in the Phase 2A summary are answered. Training and crawling stay closed. The original 12 files are not an input that this step is allowed to rewrite.
