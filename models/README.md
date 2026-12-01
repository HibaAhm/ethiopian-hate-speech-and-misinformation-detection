# Checkpoints

Model weights, tokenizers saved with a fine-tune, and optimizer states belong here or on Google Drive.

Git ignores everything in this directory except this file and `.gitkeep`. Do not commit `.pt`, `.pth`, `.bin`, `.safetensors`, or `.onnx` files.

No checkpoint is registered in `configs/config.yaml`. `models.selected` stays null until training is allowed and a run has actually finished.
