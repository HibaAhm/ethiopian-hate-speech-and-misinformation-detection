# Telegram language review

Review of the 20 records in `data/raw/telegram/fanatelevision.jsonl`. The JSONL file was not modified. No labels were changed, no text was normalized or deleted, and no further messages were collected.

`language` on every record is the registry value `am`. That field means the channel was registered as Amharic. It is not a language decision about the message text. This review does not write a detected language back into the file.

## How the estimate was made

Letters were counted after URLs were set aside. Afaan Oromoo and English use Latin letters. Amharic uses Ethiopic letters. A message was not called code-switched only because it contains a URL.

A short Amharic function-word count was used as a check. Tigrinya function words were counted the same way. The word lists are small, so a count of zero does not prove that a message is not Amharic. No message text is copied here.

## Record without Ethiopic or Latin letters

`message_id` **113530**.

The record is 28 characters and contains one URL. After that URL is removed, no Ethiopic letters and no Latin letters remain. The registry language is still `am`. The estimated language is **unknown**. It needs a person to look at the record before it is used as Amharic text.

## Estimates

| message_id | Registry language | Estimated language | Human check |
| --- | --- | --- | --- |
| 113532 | am | Amharic | Yes. Eight Ethiopic words and no Latin words, but the function-word check found none. |
| 113531 | am | Amharic | No |
| 113530 | am | unknown | Yes. No language letters once the URL is removed. |
| 113528 | am | Amharic | No |
| 113527 | am | Amharic | No |
| 113526 | am | Amharic | No |
| 113525 | am | Amharic | No |
| 113524 | am | Amharic | No |
| 113523 | am | Amharic | No |
| 113522 | am | Amharic | No |
| 113521 | am | Amharic | No |
| 113520 | am | Amharic | No |
| 113519 | am | Amharic | No |
| 113518 | am | Amharic | No |
| 113517 | am | Amharic | No |
| 113516 | am | Amharic | No |
| 113515 | am | Amharic | No |
| 113514 | am | Amharic | No |
| 113513 | am | Amharic | No |
| 113512 | am | Amharic | No |

## Counts

| Estimated language | Records |
| --- | ---: |
| Amharic | 19 |
| Afaan Oromoo | 0 |
| English | 0 |
| Code-switched | 0 |
| Unknown | 1 |

Eighteen of the Amharic estimates contain at least two Amharic function-word hits and no Tigrinya hits. None of the 20 records contain Latin letters outside a URL. A URL alone is not treated as English or as code-switching.

## Human review

Hiba, the sole researcher, completed the human language review on 2026-12-02. The record is `data/source_registry/telegram_language_review.csv`. The JSONL files were not changed.

She marked 19 `fanatelevision` messages `am` and all 20 `afanoromofana` messages `om`, with `review_status=reviewed`. Message `113530` stays `unknown` and `needs_manual_review` because the message contains only a URL. Message `113532` is included in the 19 Amharic reviews.

## Recommendations

- Keep `language: am` as the registry tag on the JSONL. The human language is stored in the review sheet.
- Leave `113530` out of an Amharic preprocessing sample.
- Do not normalize, delete, or relabel the original JSONL.
