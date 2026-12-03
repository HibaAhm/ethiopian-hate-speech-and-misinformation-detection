# Misinformation evidence protocol

No evidence page was collected for this project, and no claim was marked supported or contradicted. This protocol is the rule for later annotation.

## What counts as evidence

Evidence is a public page that states facts relevant to the claim. The annotator records the page. The annotator does not replace the page with a paraphrase that cannot be checked.

Record every evidence row with:

- `evidence_url`: a public `http` or `https` URL
- `evidence_publisher`: the institution or newsroom named on that page
- `evidence_date`: the publication or update date printed on the page, or empty if the page shows none
- `evidence_summary`: a short description of the relevant statement on that page

`supported` and `contradicted` are incomplete without those four fields. `unverified` may record the queries and pages that were checked and still found inadequate. An empty search note is not evidence that the claim is false.

## Candidate publishers

`data/source_registry/misinformation_sources.csv` lists candidate publishers. All nine rows are `not_reviewed` and `pending`. Listing a publisher here does not mean the group has permission to copy its articles, and it does not mean any claim was checked against that publisher.

The candidate list includes official Ethiopian institutions and established newsrooms:

- Ethiopian Public Health Institute
- Ministry of Health
- Ethiopian Statistical Service
- National Election Board of Ethiopia
- Ethiopian News Agency
- Addis Standard
- The Reporter Ethiopia
- BBC Amharic
- BBC Afaan Oromoo

A state source and an independent source can disagree. The protocol does not rank them in advance. The annotator records which page was used. Adjudication can require a second publisher when the first page is itself contested. That second page is another evidence row, not a silent replacement.

## What is not evidence

- The annotator's memory
- An unlabeled model score
- A screenshot with no URL
- A private message or a closed group
- A page behind a login or paywall that the group is not allowed to store
- Another social media post, unless the task is specifically about whether that post exists. A post is not confirmation of the fact it asserts

## Storage

Evidence notes belong on the claim row under `data/raw/misinformation/` once annotation starts. They are not written into the Telegram JSONL files or the benchmark TSVs. The original post text stays unchanged.
