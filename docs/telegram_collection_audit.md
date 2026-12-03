# Telegram collection audit

Audit of `data/raw/telegram/fanatelevision.jsonl`. The file was read in place. It was not rewritten, and no further messages were collected.

The channel is the approved registry row `fanatelevision`. The stored language value is the registry tag `am`. This audit did not assign a new language label.

## Record count and JSON

| Check | Result |
| --- | --- |
| Physical lines | 20 |
| Blank lines | 0 |
| Valid JSON records | 20 |
| Invalid JSON lines | 0 |

Every record has the same fields:

`message_id`, `channel_name`, `channel_username`, `text`, `message_date`, `message_url`, `collection_date`, `language`.

`message_id` is an integer on all 20 records. There are 20 distinct ids and 0 duplicate ids. All 20 records use the channel username `fanatelevision` and the channel name stored from Telegram for that public channel. `collection_date` is present and is the same value on every row.

## Text, dates, and URLs

| Check | Count |
| --- | ---: |
| Missing `text` | 0 |
| Empty `text` | 0 |
| Missing `message_date` | 0 |
| `message_date` values that include a time | 20 |
| Missing `message_url` | 0 |
| `message_url` values that do not start with `https://t.me/` | 0 |

Text length is 28 to 389 characters. The median length is 340 characters.

## Forwards and non-text content

The JSONL schema has no forward field, media field, or file field. This file cannot show whether a post was forwarded or whether it included a photo, video, or document. The collector stores the message text only. Service messages with no text were not written. A caption-only copy of a media post would look like an ordinary text record here.

## Personal information

The record fields do not include a sender name, sender id, phone number, or private user handle. The channel name and public message URL identify the public channel, not a private account.

Pattern counts inside `text`, without quoting the text:

| Pattern | Records |
| --- | ---: |
| Email address | 0 |
| Phone-number pattern | 0 |
| `@mention` | 0 |
| URL inside the text | 18 |

Those URLs are part of the public posts. They are not a separate personal-data field. They should be treated as public links during preprocessing, not copied into a report.

## Suitability for later Amharic preprocessing

The rows are usable as a small Amharic text sample, with these limits.

Script counts use the project's Ethiopic and Latin letter check:

| Script | Records as stored | After removing URLs from the text |
| --- | ---: | ---: |
| Ethiopic | 2 | 19 |
| Mixed Ethiopic and Latin | 17 | 0 |
| Latin | 1 | 0 |
| No Ethiopic or Latin letters | 0 | 1 |

Seventeen mixed rows are mixed because the post text contains a URL. After those URLs are set aside, 19 of 20 rows are Ethiopic. One row has no Ethiopic or Latin letters left, so it should not be treated as Amharic prose until someone reviews it. The review should use the file itself. This report does not quote it.

The language field remains the registry value `am` on every row. It is not a detected language. Preprocessing should keep `text` unchanged and write any normalized form to a new field. The original JSONL should stay as collected.
