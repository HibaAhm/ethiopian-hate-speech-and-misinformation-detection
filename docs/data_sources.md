# Data sources

No source is approved in this repository. The allowlists in `configs/config.yaml` and the work lists in `configs/collection.yaml` are empty. Do not add a channel, site, or platform until the checks below are written down.

The collector does not ship sample posts. A run writes files only after a real request, or after a test injects synthetic text that stays in the test process.

## What may be stored

Every kept record has the same fields:

| Field | Meaning |
| --- | --- |
| `record_id` | Stable hash of the source type, source key, and native id |
| `source_type` | `telegram`, `news`, or `social_media` |
| `source_name` | Public channel title, site name, or platform source name |
| `source_url` | Public URL of the post, article, or comment thread |
| `collected_at` | UTC time the record was written |
| `published_at` | Source time when one was present |
| `language` | Value from configuration (`am`, `om`, `en`, `mixed`, `unknown`), or empty when the source was not given one |
| `title` | Article title, when the source has one |
| `text` | Original post or article text |
| `content_role` | `message`, `article`, or `comment` |
| `native_id` | The source's own id or URL |
| `metadata` | Public source facts only |

Language is not detected. Afaan Oromoo and English can look the same to a script check. `metadata.script` is only `ethiopic`, `latin`, `mixed`, or `other`.

## What is not stored

- Usernames, user ids, phone numbers, author names, and access hashes
- Telegram member lists, private chats, groups, and invite links
- Media files
- Session strings or API credentials
- Comment author nodes on news pages

Channel titles and public channel handles are source names. They are stored as `channel_name` and `channel_handle`. A personal username is not a channel handle and is rejected if it appears as a metadata field.

## Permission record

Before enabling a source, add a short entry to the group's notes, outside Git if it contains account details:

1. Source name and public URL or channel handle.
2. Who approved it, and the date.
3. The terms, robots.txt, or official API policy that allows this use.
4. Whether public comments are included.
5. The language you are willing to assign, or a note that language is unknown.
6. What will not be collected.

Then edit the allowlist and the collection file together.

Telegram:

```yaml
# configs/config.yaml
collection:
  telegram_allowlist:
    - PublicChannelHandle
```

```yaml
# configs/collection.yaml
telegram:
  channels:
    - username: PublicChannelHandle
      language: am
  start_date: "2024-01-01"
  max_pages: 1
```

Use a real handle only after approval. `language` may be omitted.

News adapters use CSS selectors. Set `comments_permitted` to true only when the permission record allows comments, and point `selectors.comment` at the comment text. Point `selectors.comment_author` at the author node so it is removed before the text is saved. `enabled` stays false until the domain is also on `web_domain_allowlist`.

```yaml
news:
  max_pages: 1
  adapters:
    - id: example-news
      enabled: false
      source_name: "Site name"
      domains: ["example.test"]
      language: om
      permission_note: "State the terms or permission that allow collection."
      listing_urls: ["https://example.test/news"]
      comments_permitted: false
      selectors:
        link: ".story a"
        title: "h1"
        body: ".article-body"
        date: "time"
        date_attribute: "datetime"
        comment: null
        comment_author: null
        next_page: ".next"
```

Social comments need an official API. `access_mode` must be `official_api`. The repository does not register a client for any platform. A scraper, cookie session, or browser automation entry is rejected.

```yaml
social_media:
  max_pages: 1
  platforms:
    - id: platform-id
      enabled: false
      platform: platform-id
      access_mode: official_api
      source_name: "Platform source"
      permission_note: "Quote the official API term that allows this collection."
      source_url: null
```

Add the same `id` to `collection.social_platform_allowlist`.

## Public datasets

Sentiment and hate speech for the first training run come from the public Hugging Face files in `configs/huggingface_sources.yaml`. Those files are separate from the collector allowlists, which stay empty.

`python -m ehsmd.datasets` copies each file once into `data/raw/huggingface/` and writes mapped rows to `data/processed/huggingface/`. A mapped row keeps only the task the source file labeled. AfriSenti is CC BY-NC-SA 2.0. The Amharic hate-speech card does not state an SPDX license. AfriHate's data files are gated, so they are listed under `skipped` and are not downloaded.

`docs/dataset_audit.md` is the count summary from that command. It is not a training approval. Misinformation and code-switched labels are not in these files.

## Files

| Path | Contents |
| --- | --- |
| `data/raw/telegram/<handle>.jsonl` | Original Telegram records, one JSON object per line |
| `data/raw/telegram/<handle>.csv` | The same records |
| `data/raw/news/<adapter-id>.jsonl` | News articles and permitted comments |
| `data/raw/news/<adapter-id>.csv` | The same records |
| `data/raw/social_media/<platform-id>.jsonl` | Official-API comments |
| `data/raw/social_media/<platform-id>.csv` | The same records |
| `data/raw/<source>/_state/` | Resume cursor only. No post text |
| `logs/collection/` | Run logs and count files |

JSONL is the original. Existing lines are not rewritten. A repeated item is skipped. CSV is appended with the same new rows.

Git ignores the collected files. After a real run, compute a checksum and add the dataset to `configs/datasets.yaml` only if the group decides the registry entry itself may be committed. Do not commit the posts.
