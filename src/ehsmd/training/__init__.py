"""Training entry checks.

Model fitting stays blocked until configuration turns it on and a validation
report records completed annotation, agreement, and split audits.
"""

from ehsmd.training.gate import TrainingBlocked, assert_can_train, training_is_allowed

__all__ = ["TrainingBlocked", "assert_can_train", "training_is_allowed"]
