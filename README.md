# StrokeSense

**AI-powered offline signature verification using a Siamese Convolutional Neural Network (CNN).**

StrokeSense compares two signature images and predicts whether they are a matching pair. The model learns a 128-dimensional representation for each signature and compares the representations using Euclidean distance.

## Model overview

- **Architecture:** Siamese CNN with shared encoder weights
- **Input:** 1-channel grayscale image, 155 × 220 pixels
- **Embedding:** 128-dimensional, L2-normalized
- **Distance metric:** Euclidean distance
- **Training objective:** Contrastive loss (margin = 1.0)
- **Decision threshold:** 0.4184077084
- **Decision rule:** predict a match when distance ≤ threshold

Both images pass through the same encoder. Similar signatures should produce embeddings that are close together; non-matching signatures should produce embeddings farther apart.

## Evaluation results

The following metrics were measured on the held-out test pairs using the validation-selected threshold of **0.4184077084**.

| Metric | Result | Meaning |
|---|---:|---|
| **Accuracy** | **89.81%** | 776 of 864 test pairs were classified correctly. |
| **Precision** | **87.89%** | Of pairs predicted as matching, 87.89% were actual matches. |
| **Recall (TPR)** | **92.36%** | 92.36% of actual matching pairs were correctly identified. |
| **F1-score** | **90.07%** | Harmonic mean of precision and recall. |
| **ROC-AUC** | **0.9655** | Strong ranking separation between matching and non-matching pairs across thresholds. |
| **False Acceptance Rate (FAR)** | **12.73%** | 55 of 432 non-matching pairs were incorrectly accepted as matches. |
| **False Rejection Rate (FRR)** | **7.64%** | 33 of 432 matching pairs were incorrectly rejected. |

### Confusion matrix

| Actual \ Predicted | Non-matching | Matching |
|---|---:|---:|
| **Non-matching** | 377 (True Negative) | 55 (False Positive) |
| **Matching** | 33 (False Negative) | 399 (True Positive) |

- **True Negative (377):** correctly rejected non-matching pairs.
- **False Positive (55):** non-matching pairs incorrectly accepted as matches.
- **False Negative (33):** matching pairs incorrectly rejected.
- **True Positive (399):** correctly accepted matching pairs.

### Evaluation visualisations

The confusion matrix and ROC curve are intended to be displayed below. Add the two image files to the repository at the paths shown:

- `docs/images/confusion_matrix.jpg`
- `docs/images/roc_curve.jpg`

Once those image files are committed, the Markdown image embeds below will render automatically.

![StrokeSense confusion matrix](docs/images/confusion_matrix.jpg)

![StrokeSense ROC curve](docs/images/roc_curve.jpg)

## Metric interpretation

The model's recall (92.36%) is higher than its precision (87.89%), meaning it identifies most matching pairs but also accepts some non-matching pairs. For signature verification, the **FAR of 12.73% deserves particular attention**, because a false acceptance means a non-matching signature is treated as a match.

The ROC-AUC of 0.9655 suggests that the model ranks matching pairs above non-matching pairs well across a range of thresholds. A high AUC does not, by itself, guarantee a low FAR at the selected operating threshold.

## Important evaluation limitation

The test evaluation contains **864 generated pairs from 9 held-out writers**. Source images are reused across generated pairs, so the 864 pairs are not 864 independent writers or independent real-world cases. These results are a promising experimental baseline, not evidence of production-grade identity verification.

Before real-world use, evaluate more writers and capture conditions, inspect skilled-forgery results separately from random negatives, and select the operating threshold according to the application's risk requirements.

## Preprocessing contract

The inference pipeline must reproduce the training preprocessing:

1. Convert to grayscale.
2. Apply Gaussian blur with a 3 × 3 kernel.
3. Apply Otsu thresholding with binary inversion for foreground detection.
4. Crop the signature bounding box with an 8-pixel margin.
5. Resize while preserving aspect ratio.
6. Pad with white pixels to 155 × 220.
7. Convert to float32 and scale pixels to [0, 1].

See [model configuration](models/strokesense_config.json) and [evaluation metrics](models/evaluation_metrics.json).

## Repository contents

- `models/strokesense_config.json` — model and preprocessing configuration
- `models/evaluation_metrics.json` — test metrics and confusion-matrix counts
- `models/training_history.csv` — training and validation loss history
- `models/README.md` — model-artifact notes

The trained PyTorch checkpoint files are distributed separately because of GitHub's browser upload limit. See the repository's Releases page when the model release asset is published.

## Disclaimer

StrokeSense is an academic / experimental project. It should not be used as the sole basis for legal, financial, identity, or other high-impact decisions.
