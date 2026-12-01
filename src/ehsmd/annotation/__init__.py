"""Annotation record checks.

The schema is loaded from ``configs/labels.yaml``. Records that fail these
checks must be fixed before any training split is built.
"""

from ehsmd.annotation.schema import AnnotationError, validate_record

__all__ = ["AnnotationError", "validate_record"]
