"""``python -m ehsmd.datasets`` downloads and audits the public datasets."""

from __future__ import annotations

import json
import sys

from ehsmd.datasets.acquire import prepare_catalog
from ehsmd.training import training_is_allowed
from ehsmd.config import load_config, project_root


def main() -> int:
    """Prepare datasets and print the audit status. Training is not started."""
    report = prepare_catalog()
    root = project_root()
    allowed = training_is_allowed(root / load_config()["paths"]["validation_report"])
    print(
        json.dumps(
            {
                "status": report["status"],
                "training_allowed": allowed,
                "datasets": len(report["label_audit"]["datasets"]),
            },
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
