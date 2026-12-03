# Social media data collection plan

This plan covers public content the project may acquire later. It does not authorize a new collection. The working registry is `data/source_registry/social_media_sources.csv`. Every non-Telegram row is pending, and no official API client is registered for Facebook, X, TikTok, or YouTube.

## What is already in the repository

Telegram public channels are collected only through `python -m collection.telegram`, and only when `data/source_registry/telegram_sources.csv` says `approved`. Two channels have 20 messages each. Four channels are pending and were not contacted. The collector stores the public channel title, public username, message id, original text, message date, public `https://t.me/` URL, collection date, and the registry language. It does not store sender ids, phone numbers, member lists, or media files.

The older collector `python -m ehsmd.collection` still reads the empty allowlists in `configs/collection.yaml`. An empty allowlist is a refusal, not a license to crawl.

## Platforms

| Platform | Access that would be allowed | Current state |
| --- | --- | --- |
| Telegram | Telethon user API, public broadcast channels on the approved registry | Two channels collected, 20 messages each. Four pending |
| News comments | A page the site terms and robots.txt allow, with author nodes removed | Not enabled. No comment was stored |
| Facebook | Official API, if the group later obtains permission and a registered client | Pending. Do not scrape |
| X | Official API, if the group later obtains permission and a registered client | Pending. Do not scrape |
| TikTok | Official API, if the group later obtains permission and a registered client | Pending. Do not scrape |
| YouTube | Official API for metadata or captions, if permission is recorded | Pending. Do not download videos |

## Restrictions

- Do not access private accounts, private groups, private channels, or invite links.
- Do not bypass a login, paywall, rate limit, or platform restriction.
- Do not collect a platform just because a public page is visible in a browser.
- `access_mode` for a new social source must be an official API. A cookie session or browser automation entry is out of scope.
- Store the public source name, public URL, original text, source date, collection date, and registry language.
- Do not store personal usernames, user ids, phone numbers, email addresses, or author display names unless a later ethics decision says a specific field is required. No such decision is recorded.
- Keep raw JSONL append-only under `data/raw/social_media/`. Do not write into `data/raw/huggingface/`.
- Cap a first collection at a small reviewed batch. The Telegram test batch is 20 messages per channel. Do not raise that cap without asking the group.

## Rate limits and privacy

Telegram flood waits are retried up to the existing policy and then the run stops. A news or social fetcher must sleep between requests and must stop when the platform tells it to wait. The audit script may count email and phone patterns. It must not print the matched text.

Code-switched posts are a project target, but no code-switched corpus has been collected. Latin text is not automatically English, and Ethiopic text is not automatically Amharic. Language stays the registry value until a person reviews the message.

## Before a new source is approved

1. Record the public URL or channel handle.
2. Record who approved it, the date, and the terms or API policy that allow this use.
3. Set `permission_status` and `approval_status` in the registry. The collector must not do this by itself.
4. Run a dry-run.
5. Collect a small batch and audit counts before any further collection.
