"""Text normalization and script detection for Amharic, Afaan Oromoo, and mixed posts.

These helpers clean characters and report which script is present. They do not
identify language inside Latin-only text, and they do not assign labels.
"""

from ehsmd.preprocessing.text import ScriptProfile, detect_script, normalize_text

__all__ = ["ScriptProfile", "detect_script", "normalize_text"]
