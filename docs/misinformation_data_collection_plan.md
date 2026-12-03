# Misinformation data collection plan

There is no labeled misinformation dataset in this repository. The benchmark files are sentiment and hate speech. The 40 Telegram messages are unlabeled for every project task. AfriHate was not downloaded, and it is a hate-speech collection rather than a misinformation collection.

## What will be collected

After the supervisor approves the label guidelines, annotators create claim rows from text the group already has permission to use. The first candidate pool is:

- `data/raw/telegram/fanatelevision.jsonl` (20 messages, registry language `am`)
- `data/raw/telegram/afanoromofana.jsonl` (20 messages, registry language `om`)

Those files are not copied into claim rows in this phase. Additional Telegram channels stay pending until the team approves them. News pages stay pending until terms and robots.txt are reviewed.

Evidence pages are not bulk-downloaded. An annotator records the specific public URL used for a claim. Candidate publishers are listed in `data/source_registry/misinformation_sources.csv` with `approval_status=pending`. The column template is `docs/misinformation_source_registry_template.csv`.

## What will not be collected

- Invented claims, invented evidence, or model-generated labels presented as gold
- Full archives of copyrighted news sites
- Private accounts, private groups, or pages behind a login
- Personal identifiers that are not required to cite a public source

## Order of work

1. Supervisor accepts or replaces the pending labels `supported`, `contradicted`, `unverified`, and `not_checkable`.
2. Supervisor reviews the candidate evidence publishers. No publisher is approved in the current CSV.
3. Annotate a small pilot from the 40 Telegram messages under `docs/misinformation_annotation_workflow.md`.
4. Report agreement. Do not set an agreement minimum inside the data file.
5. Only then decide whether more public posts are needed. That decision is a new approval, not an automatic crawl.

English and code-switched claims are in scope, but the repository has no collected English or code-switched corpus to annotate yet.
