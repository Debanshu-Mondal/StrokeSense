# StrokeSense model artifacts

This directory contains the model configuration, evaluation metrics, and training history.

## Model files

The trained PyTorch checkpoints are distributed separately because they exceed the GitHub web upload limit:

- `strokesense_best.pth` — best training checkpoint (uploaded separately as a release asset).
- `strokesense_model.pth` — additional PyTorch model export/checkpoint.

## Inference configuration

- Input: 1-channel grayscale image, 155 × 220 pixels.
- Embedding: 128-dimensional, L2-normalized.
- Distance: Euclidean.
- Verification threshold: 0.41840770840644836.
- Decision: accept as matching when distance is less than or equal to the threshold.

The inference implementation must reproduce the preprocessing recorded in `strokesense_config.json`.
