# Phase 1 quality audit

This report was generated from local files. It records counts, field names, and checksum comparisons. It does not quote social media messages or article text.

## Telegram JSONL

### `data/raw/telegram/afanoromofana.jsonl`

- Records: 20
- Blank lines: 0
- Invalid JSON lines: 0
- Missing text: 0
- Empty text: 0
- Missing ids: 0
- Duplicate ids: 0
- Missing dates: 0
- Missing URLs: 0
- URLs outside https://t.me/: 0
- Registry language counts: {'om': 20}
- Script counts: {'latin': 20}
- Script counts after URL removal: {'latin': 20}
- Unexpected fields: []
- Records with an email pattern: 0
- Records with a phone pattern after URL removal: 0
- Records with an @mention after URL removal: 0

### `data/raw/telegram/fanatelevision.jsonl`

- Records: 20
- Blank lines: 0
- Invalid JSON lines: 0
- Missing text: 0
- Empty text: 0
- Missing ids: 0
- Duplicate ids: 0
- Missing dates: 0
- Missing URLs: 0
- URLs outside https://t.me/: 0
- Registry language counts: {'am': 20}
- Script counts: {'ethiopic': 2, 'mixed': 17, 'latin': 1}
- Script counts after URL removal: {'ethiopic': 19, 'other': 1}
- Unexpected fields: []
- Records with an email pattern: 0
- Records with a phone pattern after URL removal: 0
- Records with an @mention after URL removal: 0


## Benchmark files

Registered gold files checked: 9.
Checksum matches: 9.
Checksum mismatches: 0.
Row-count matches: 9.
Row-count mismatches: 0.

- `data/raw/huggingface/afrisenti-amh/test.tsv`: rows 1999, sha256 match True, row match True, labels {'positive': 438, 'negative': 1337, 'neutral': 224}.
- `data/raw/huggingface/afrisenti-amh/train.tsv`: rows 5984, sha256 match True, row match True, labels {'negative': 1548, 'neutral': 3104, 'positive': 1332}.
- `data/raw/huggingface/afrisenti-amh/validation.tsv`: rows 1497, sha256 match True, row match True, labels {'neutral': 776, 'positive': 333, 'negative': 388}.
- `data/raw/huggingface/afrisenti-orm/test.tsv`: rows 2096, sha256 match True, row match True, labels {'neutral': 901, 'negative': 733, 'positive': 462}.
- `data/raw/huggingface/afrisenti-orm/train.tsv`: rows 11763, sha256 match True, row match True, labels {'neutral': 4569, 'negative': 1929, 'positive': 5265}.
- `data/raw/huggingface/afrisenti-orm/validation.tsv`: rows 396, sha256 match True, row match True, labels {'neutral': 125, 'negative': 117, 'positive': 154}.
- `data/raw/huggingface/amharic-hate-speech/annotators-test.tsv`: rows 1501, sha256 match None, row match None, labels {}.
- `data/raw/huggingface/amharic-hate-speech/annotators-train.tsv`: rows 12000, sha256 match None, row match None, labels {}.
- `data/raw/huggingface/amharic-hate-speech/annotators-validation.tsv`: rows 1500, sha256 match None, row match None, labels {}.
- `data/raw/huggingface/amharic-hate-speech/test.tsv`: rows 1501, sha256 match True, row match True, labels {'hate': 702, 'normal': 535, 'offensive': 264}.
- `data/raw/huggingface/amharic-hate-speech/train.tsv`: rows 12000, sha256 match True, row match True, labels {'offensive': 2240, 'normal': 4477, 'hate': 5283}.
- `data/raw/huggingface/amharic-hate-speech/validation.tsv`: rows 1500, sha256 match True, row match True, labels {'hate': 679, 'normal': 542, 'offensive': 279}.

## Derived processed JSONL

These files are mapped copies. The raw TSV files were not rewritten.

- `data/processed/huggingface/afrisenti-amh-test.jsonl`: records 1999.
- `data/processed/huggingface/afrisenti-amh-train.jsonl`: records 5984.
- `data/processed/huggingface/afrisenti-amh-validation.jsonl`: records 1497.
- `data/processed/huggingface/afrisenti-orm-test.jsonl`: records 2096.
- `data/processed/huggingface/afrisenti-orm-train.jsonl`: records 11763.
- `data/processed/huggingface/afrisenti-orm-validation.jsonl`: records 396.
- `data/processed/huggingface/amharic-hate-speech-test.jsonl`: records 1501.
- `data/processed/huggingface/amharic-hate-speech-train.jsonl`: records 12000.
- `data/processed/huggingface/amharic-hate-speech-validation.jsonl`: records 1500.

## News JSONL

No news JSONL files were found.

## Source registries

- `telegram`: present True, data rows 6, approval counts {'approved': 2, 'pending': 4}.
- `news`: present True, data rows 6, approval counts {'pending': 6}.
- `social_media`: present True, data rows 6, approval counts {'see_telegram_registry': 1, 'pending': 5}.
- `misinformation`: present True, data rows 9, approval counts {'pending': 9}.
