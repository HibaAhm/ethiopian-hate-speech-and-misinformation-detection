"""Unicode cleanup and Ethiopic/Latin script detection."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Main Ethiopic block plus supplement, extended, extended-A, and extended-B.
ETHIOPIC_RE = re.compile(
    r"[\u1200-\u137F\u1380-\u139F\u2D80-\u2DDF\uAB00-\uAB2F\U0001E7E0-\U0001E7FF]"
)
LATIN_RE = re.compile(r"[A-Za-z]")
ZERO_WIDTH_RE = re.compile(r"[\u200B-\u200D\uFEFF]")
WHITESPACE_RE = re.compile(r"\s+")


@dataclass(frozen=True)
class ScriptProfile:
    """Letter counts for the scripts this project expects.

    ``label`` describes the script mix, not the language. Latin-only text may
    be Afaan Oromoo, English, or a code-switched mix of the two. That
    distinction is left to annotation.
    """

    ethiopic: int
    latin: int

    @property
    def label(self) -> str:
        has_ethiopic = self.ethiopic > 0
        has_latin = self.latin > 0
        if has_ethiopic and has_latin:
            return "mixed"
        if has_ethiopic:
            return "ethiopic"
        if has_latin:
            return "latin"
        return "other"


def normalize_text(text: str) -> str:
    """Return NFC text with zero-width characters removed and whitespace collapsed.

    Ethiopic punctuation is preserved. Latin text is not lowercased; that is a
    later experiment controlled by configuration.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    normalized = unicodedata.normalize("NFC", text)
    normalized = ZERO_WIDTH_RE.sub("", normalized)
    normalized = WHITESPACE_RE.sub(" ", normalized).strip()
    return normalized


def detect_script(text: str) -> ScriptProfile:
    """Count Ethiopic and Latin letters after normalization."""
    cleaned = normalize_text(text)
    return ScriptProfile(
        ethiopic=len(ETHIOPIC_RE.findall(cleaned)),
        latin=len(LATIN_RE.findall(cleaned)),
    )
