"""Validate entries in the dataset registry.

The registry lists datasets the project is allowed to read. It is empty until
a dataset is actually acquired. This module does not download or create data.
"""

from __future__ import annotations

from typing import Any

REQUIRED_DATASET_FIELDS = (
    "id",
    "name",
    "location",
    "license",
    "languages",
    "tasks",
    "sha256",
    "source_url",
)

PLACEHOLDER_CHECKSUMS = {"", "todo", "tbd", "changeme", "none"}


def validate_dataset_registry(registry: dict[str, Any]) -> None:
    """Raise ``ValueError`` when a registry entry is incomplete or invented.

    An empty ``datasets`` list is accepted. Every later entry needs a real
    checksum computed from the acquired file, plus license and location fields.
    """
    if "datasets" not in registry or not isinstance(registry["datasets"], list):
        raise ValueError("dataset registry must contain a datasets list")

    seen_ids: set[str] = set()
    for index, item in enumerate(registry["datasets"]):
        if not isinstance(item, dict):
            raise ValueError(f"datasets[{index}] must be a mapping")
        missing = [field for field in REQUIRED_DATASET_FIELDS if field not in item]
        if missing:
            raise ValueError(f"datasets[{index}] is missing {', '.join(missing)}")
        dataset_id = str(item["id"]).strip()
        if not dataset_id:
            raise ValueError(f"datasets[{index}] has an empty id")
        if dataset_id in seen_ids:
            raise ValueError(f"duplicate dataset id: {dataset_id}")
        seen_ids.add(dataset_id)
        checksum = str(item["sha256"]).strip().lower()
        if checksum in PLACEHOLDER_CHECKSUMS:
            raise ValueError(f"datasets[{index}] needs a sha256 computed from the file")
        if not isinstance(item["languages"], list) or not item["languages"]:
            raise ValueError(f"datasets[{index}] needs a languages list")
        if not isinstance(item["tasks"], list) or not item["tasks"]:
            raise ValueError(f"datasets[{index}] needs a tasks list")
