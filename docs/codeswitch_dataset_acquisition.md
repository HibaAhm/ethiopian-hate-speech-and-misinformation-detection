# Code-switched dataset acquisition

Checked on 1 December 2026. No code-switched text was copied into this repository, and no examples were written to stand in for collected data.

## What was found

[AfriSwitch](https://huggingface.co/datasets/intronhealth/AfriSwitch) is a public speech benchmark, CC BY-NC-SA 4.0, evaluation split only. The card lists Amharic at 5.00 hours and 1,229 utterances, and Oromo at 4.25 hours and 1,217 utterances. Transcriptions mark English spans. The only load example on the card uses the Hausa config, so this note does not guess the Amharic or Oromo config name. It is not a social-media text training set. It was not downloaded.

The OSF record [10.17605/osf.io/95u8h](https://doi.org/10.17605/osf.io/95u8h) describes two Afaan Oromoo-English conversation transcripts totaling 1 hour 30 minutes. The retrieved abstract does not state a license. The transcripts were not copied.

A dissertation at [10.18136/pe.2026.988](https://doi.org/10.18136/pe.2026.988) describes about 21 hours of Afaan Oromoo conversation and 140 bilingual clauses in the fully transcribed subset. It was not found as a released classification dataset. It was not downloaded.

The [Amharic-English parallel corpus](https://www.dke.ovgu.de/findke/en/Research/Data+Sets/Amharic_English+Parallel+Corpus-p-1144.html) has 145,820 translation sentences for research use. Parallel sentences are not code-switched posts, so this corpus is not suitable for the code-switch task.

## If the group needs social-media code-switching

1. Keep using approved public posts only. Do not collect a pending channel for this purpose.
2. Use the human language field in `data/source_registry/telegram_language_review.csv`. Hiba completed that review on 2026-12-02. Message 113530 remains unknown.
3. Mark a post `mixed` only when a reviewer sees more than one language in the text. A URL is not code-switching. Latin script is not automatically English, and it is not automatically Afaan Oromoo.
4. Do not invent mixed sentences to enlarge the set.
5. AfriSwitch can be an evaluation transcript set only after the group accepts CC BY-NC-SA 4.0. It does not fill the social-media training gap.
