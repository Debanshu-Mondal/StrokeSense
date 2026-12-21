# StrokeSense

**AI-powered offline signature verification using a Siamese Convolutional Neural Network (CNN).**

StrokeSense compares two signature images and predicts whether they are a matching pair. The model learns a 128-dimensional representation for each signature and compares the representations using Euclidean distance.

## Model overview

- **Architecture:** Siamese CNN with shared encoder weights.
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

The confusion matrix and ROC curve below summarize the model's held-out test performance.

![StrokeSense confusion matrix](docs/images/confusion_matrix.svg)

![StrokeSense ROC curve](docs/images/roc_curve.svg)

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


StrokeSense V2 — AI-Powered Signature Verification

Overview

StrokeSense V2 is an improved version of the AI-powered signature verification system. It uses a Siamese Convolutional Neural Network (CNN) to compare two handwritten signatures and determine whether they are likely to belong to the same writer.

Unlike conventional image classification approaches, StrokeSense learns a compact feature representation (embedding) for each signature and compares the embeddings using Euclidean distance.

V2 focuses on improving feature extraction, image consistency, training stability, and evaluation reliability.

What's New in V2?

- Siamese CNN architecture: Uses two branches sharing the same CNN encoder to learn signature similarity.
- 128-dimensional embeddings: Converts each signature into a normalized feature vector.
- Improved image preprocessing: Applies grayscale conversion, Gaussian blur, inverted Otsu thresholding, bounding-box cropping, and aspect-ratio-preserving resizing.
- Combined datasets: Uses CEDAR and GPDS signature datasets.
- Writer-independent evaluation: Separates writers across training, validation, and testing to reduce identity leakage.
- Contrastive loss: Trains the model to bring matching signatures closer and push non-matching signatures apart.
- Training improvements: Uses AdamW, learning-rate scheduling, gradient clipping, and early stopping.
- GPU acceleration: Supports distributed training across multiple GPUs using PyTorch DistributedDataParallel.

Datasets

StrokeSense V2 uses two signature datasets:

Dataset| Images| Description
CEDAR| 2,640| 55 writers, with 24 genuine and 24 forged signatures per writer
GPDS| 8,100| Genuine and forged signatures with writer information
Total| 10,740| Combined image inventory

Dataset Preparation

Both datasets are organized into a common structure using image paths, writer IDs, and genuine/forged labels.

The original GPDS partitions were audited for writer overlap. To support a more reliable evaluation, the combined data was organized using writer-aware partitioning.

Image Preprocessing

Every signature image passes through the following preprocessing pipeline:

1. Grayscale Conversion — Converts images into a single channel, removing unnecessary color information.
2. Gaussian Blur (3×3) — Reduces small image noise and scanning artifacts.
3. Inverted Otsu Thresholding — Separates dark signature strokes from the light background.
4. Bounding-Box Cropping — Removes excessive whitespace surrounding the signature.
5. Margin Addition — Retains an 8-pixel margin around the cropped signature.
6. Aspect-Ratio-Preserving Resize — Resizes the signature without distorting its original proportions.
7. Canvas Standardization — Places the signature on a white 155 × 220 pixel canvas.
8. Normalization — Converts pixel values from the 0–255 range to the 0–1 range before model input.

Preprocessed images are cached in "uint8" format to reduce memory consumption.

Model Architecture

The V2 architecture consists of a shared CNN encoder followed by an embedding projection head.

CNN Encoder

The encoder contains four convolutional blocks:

Block| Input Channels| Output Channels
1| 1| 32
2| 32| 64
3| 64| 128
4| 128| 256

Each block contains:

- Convolutional layer
- Batch Normalization
- ReLU activation
- Max Pooling

Embedding Network

After convolutional feature extraction:

- Adaptive Average Pooling produces a 4 × 6 feature map.
- A fully connected layer projects features to 512 dimensions.
- ReLU and Dropout are applied.
- A final fully connected layer generates a 128-dimensional embedding.
- L2 normalization is applied to the embedding.

Similarity Measurement

The two embeddings are compared using Euclidean distance:

[
D(x_1,x_2)=|f(x_1)-f(x_2)|_2
]

A smaller distance indicates greater similarity between the signatures.

Training Methodology

V2 uses Contrastive Loss to train the Siamese network.

- Positive pairs have a label of "1" and represent genuine signatures from the same writer.
- Negative pairs have a label of "0" and represent non-matching comparisons.

The training objective encourages positive pairs to have smaller embedding distances and negative pairs to be separated by a margin.

Training Configuration

Parameter| Configuration
Framework| PyTorch
Optimizer| AdamW
Learning Rate| 0.00001
Weight Decay| 0.00001
Contrastive Margin| 1.0
Embedding Dimension| 128
Input Size| 155 × 220
Precision| FP32
Gradient Clipping| 1.0
Learning Rate Scheduler| ReduceLROnPlateau
Early Stopping| Enabled
Multi-GPU Training| DistributedDataParallel

Evaluation

The model is evaluated using a writer-independent protocol, ensuring that writers in the evaluation partitions are not present in the training partition.

Evaluation metrics include:

- Accuracy
- Precision
- Recall
- F1-Score
- ROC-AUC
- Equal Error Rate (EER)
- False Acceptance Rate (FAR)
- False Rejection Rate (FRR)
- Confusion Matrix

Important: The decision threshold is selected using validation data and should not be optimized using the final test set.

V2 Benchmark Results

The following are the recorded V2 results on the writer-independent benchmark:

Metric| Validation| Test
Accuracy| 88.86%| 87.48%
ROC-AUC| 94.19%| 94.26%
FAR| 13.03%| 19.90%
FRR| 9.26%| 5.13%

These results are specific to the recorded writer-independent evaluation protocol and should not be compared directly with results from earlier splits.

Technologies Used

- Python
- PyTorch
- NumPy
- Pandas
- OpenCV
- Pillow
- Scikit-learn
- Matplotlib
- CUDA
- NVIDIA NCCL
- Kaggle Notebooks

Project Status

Version: 2.0

Status: Baseline training and writer-independent evaluation completed.

V2 establishes the current baseline for further experimentation. Future versions will investigate alternative feature-extraction methods and additional learning strategies to improve signature verification performance.

Future Improvements

- Attention-based feature extraction.
- Handwritten text recognition (HTR) pretraining.
- Improved hard-negative sampling.
- Threshold calibration and robustness testing.
- Model optimization for deployment.
- API-based signature verification.

---

StrokeSense — Learning the identity behind every signature.
