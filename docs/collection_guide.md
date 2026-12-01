# Collection guide

The collectors read public Amharic, Afaan Oromoo, and code-switched text. They do not label it and they do not train a model. No channel, site, or social platform is enabled in the committed configuration.

From the repository root:

```powershell
$env:PYTHONPATH = "src"
python -m ehsmd.collection telegram --dry-run
python -m ehsmd.collection news --dry-run
python -m ehsmd.collection social --dry-run
```

With the current empty configuration each command exits with code 2 and prints a JSON error. That is the expected result. Nothing is written under `data/raw/`.

`--dry-run` checks the configuration and does not open Telegram, fetch a site, or call an official API.

## Telegram

1. Create an API id and hash at [my.telegram.org](https://my.telegram.org).
2. Copy `.env.example` to `.env` and set `TELEGRAM_API_ID`, `TELEGRAM_API_HASH`, and `TELEGRAM_SESSION_NAME`.
3. Add the public channel handle to `collection.telegram_allowlist` and to `telegram.channels` in `configs/collection.yaml`. See `docs/data_sources.md`.
4. Set `start_date` or `max_pages`. A live run without either bound is refused.
5. Authorize the session once. This uses Telethon's own login prompt and does not read messages:

```powershell
python -m ehsmd.collection telegram --login
```

6. Dry-run, then collect a small slice:

```powershell
python -m ehsmd.collection telegram --dry-run
python -m ehsmd.collection telegram --max-pages 1
```

The client accepts only a public broadcast channel with a public username. Groups, private channels, invite links, and user accounts are refused before messages are read. Member lists and media files are not requested.

Pages are requested from oldest to newest. After each page the resume cursor stores the last completed message id. Run the same command again to continue. Messages already present in the JSONL file are not appended again.

Telegram rate limits are waited out up to `max_flood_wait_seconds`. A longer wait stops the run and leaves the cursor in place.

The session file is created under `sessions/` and is gitignored. Do not commit it.

## News

News pages are parsed with BeautifulSoup. Selectors live on each adapter. Scrapy is not used: a crawl framework would make the allowlist, robots.txt check, and dry-run easier to bypass. The HTTP client is the boundary instead.

Before a live run:

- Put the hostname on `web_domain_allowlist`.
- Set `enabled: true` and write a `permission_note`.
- Set `news.max_pages` or pass `--max-pages`.
- Leave `comments_permitted` false unless comments are allowed. The comment selector must match the comment text, and `comment_author` must match the author node so that node is removed.

```powershell
python -m ehsmd.collection news --dry-run
python -m ehsmd.collection news --max-pages 1
```

The client sends `EHS-MD-research/0.1` as its user agent. It does not pretend to be a browser. It reads `robots.txt` and refuses a disallowed URL. A redirect to a host outside the adapter's domains is refused. HTTP 429 and 503 responses use `Retry-After` when it is present.

Article text is the text inside the configured body node. Tags are not stored. The characters of that text are not normalized.

## Social comments

```powershell
python -m ehsmd.collection social --dry-run
python -m ehsmd.collection social --max-pages 1
```

Dry-run with an enabled platform does not call a network client. A live run refuses the platform until code registers an official API factory:

```python
from ehsmd.collection.social import SocialComment, SocialPage, register_social_client

class ExampleOfficialClient:
    def fetch_page(self, *, cursor, page_size):
        return SocialPage(comments=[], next_cursor=None)

register_social_client("platform-id", lambda platform: ExampleOfficialClient())
```

`SocialComment` has no author field. The client must drop usernames and user ids before it returns a comment. `access_mode: scrape` is rejected. Do not add cookie, browser, or unofficial-endpoint clients.

## Output and statistics

A completed run prints JSON counts. The counts do not include post text. The same object is written under `logs/collection/`, which Git ignores.

| Count | Meaning |
| --- | --- |
| `written` | New records appended |
| `would_write` | Records a dry run with an injected source would have stored |
| `duplicates` | Items already in the raw file |
| `identical_text` | New items whose text matches an earlier item; they are still stored when the native id differs |
| `skipped_empty` | Messages with no text |
| `skipped_out_of_range` | Telegram messages outside the configured dates |
| `skipped_permission` | URLs refused by the allowlist or robots.txt |
| `errors` | Pages that failed after retries |

Raw files:

```text
data/raw/telegram/<handle>.jsonl
data/raw/telegram/<handle>.csv
data/raw/news/<adapter-id>.jsonl
data/raw/news/<adapter-id>.csv
data/raw/social_media/<platform-id>.jsonl
data/raw/social_media/<platform-id>.csv
```

JSONL is the original. Collection appends new lines and does not rewrite old ones. The resume cursor is `data/raw/<source>/_state/<name>.json`. Deleting the cursor makes the next run read from the start; existing record ids are still skipped.

## Tests

```powershell
pytest
```

The collection tests use synthetic strings and local HTML. They do not call Telegram or a public website. `tests/test_collection_cli.py` runs the three dry-run commands against the empty committed configuration.
