# Misinformation task definition

Misinformation detection is a core project task. No labeled misinformation dataset is in the repository yet. This document defines the task the group will annotate. It does not label any post.

## What is being judged

The unit of annotation is a claim, not a whole social media post. One post can contain no claim, one claim, or several claims. Each claim is a separate row. The original post text is copied onto that row and is not rewritten.

A claim is a statement that a reader can check against evidence. Opinions, insults, prayers, and slogans without a checkable proposition are not claims. They are marked `not_checkable` in the pending label set. They are not marked false.

Sentiment and hate speech are separate judgments. A negative sentence is not misinformation. A hate-speech sentence is not misinformation. Those labels stay empty on a misinformation row until a separate annotation pass fills them.

## What the task does not do

- It does not treat an unverified claim as false.
- It does not infer that the author intended to deceive.
- It does not invent evidence, a source, or a label.
- It does not call a post misinformation because the model, or an annotator, disagrees with it and has no source.

## Pending label set

The claim labels proposed for supervisor approval are `supported`, `contradicted`, `unverified`, and `not_checkable`. They are defined in `docs/misinformation_label_guidelines.md`. They are not yet the labels in `configs/labels.yaml`.

`configs/labels.yaml` currently lists `no_claim`, `unverified`, `misleading`, `supported`, and `not_applicable`. That file was not changed. The supervisor needs to choose which set the project will use before annotation starts.

## Evidence

`supported` and `contradicted` require a recorded evidence URL, publisher, date, and short summary. `unverified` means a checkable claim was seen and no adequate evidence was recorded. It does not mean the claim is false.

## Languages

Claims may be in Amharic, Afaan Oromoo, English, or a code-switched mix. The language field is chosen by the annotator from the project language list. Script detection is not that decision.

## Current data

The 40 collected Telegram messages and the benchmark files have no project misinformation labels. Benchmark sentiment and hate-speech labels stay on their own rows. They are not copied onto a misinformation label.
