# News permission review

Checked on 1 December 2026 from this machine. No article page was downloaded. Every news row is still `permission_status=not_reviewed` and `approval_status=pending`.

| Source | Check | Result |
| --- | --- | --- |
| Fana Broadcasting Corporate | `https://www.fanabc.com/robots.txt` | The host `www.fanabc.com` did not resolve. Terms were not retrieved. The registry URL was not replaced. |
| Ethiopian Broadcasting Corporation | `https://www.ebc.et/robots.txt` | HTTP 404. A missing robots file is not permission to crawl. Terms were not reviewed. |
| Oromia Broadcasting Network | none | The registry has no confirmed website URL, so nothing was requested. |
| Addis Standard | `https://addisstandard.com/robots.txt` | HTTP 403. No article was downloaded. |
| BBC Amharic and BBC Afaan Oromoo | `https://www.bbc.com/robots.txt` | HTTP 200. The file points to `https://www.bbc.co.uk/terms` and says not to scrape, create datasets, or use the content for model training. |

The news collector was not run against these sites. A later approval still needs a person to record the terms decision and set both `permission_status=reviewed_allowed` and `approval_status=approved`. BBC content should not be approved for dataset creation on the terms read here.
