# Colab notebooks

GPU training and other heavy experiments belong in this folder, not in the default local path.

When the first notebook is added, it should:

1. Install project dependencies without replacing Colab's CUDA build of PyTorch unless that replacement is intentional.
2. Read secrets from Colab secrets or a local `.env` that is never committed.
3. Mount Drive, or another store outside Git, for raw data and checkpoints.
4. Refuse to call the training entry point until `data/validation/report.json` passes the gate in `src/ehsmd/training/gate.py`.

Do not put result tables in a notebook until the run that produced them is saved with the data checksum, config, and seed.
