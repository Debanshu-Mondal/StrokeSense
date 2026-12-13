import cv2
import numpy as np
import torch
from pathlib import Path


# Values taken directly from strokesense_config.json
IMAGE_HEIGHT = 155
IMAGE_WIDTH = 220
CROP_MARGIN = 8
BLUR_KERNEL = (3, 3)


def preprocess_signature(image_path):
    """
    Preprocess a signature image according to the
    StrokeSense configuration.

    Returns:
        torch.Tensor: Image tensor with shape (1, 155, 220)
    """

    image_path = str(image_path)

    # 1. Read image in grayscale
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if image is None:
        raise ValueError(f"Could not read image: {image_path}")

    # 2. Apply Gaussian blur
    blurred = cv2.GaussianBlur(image, BLUR_KERNEL, 0)

    # 3. Apply Otsu thresholding
    # Assumption: signature ink is darker than the background.
    _, binary = cv2.threshold(
        blurred,
        0,
        255,
        cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )

    # 4. Find signature boundaries
    points = cv2.findNonZero(binary)

    if points is None:
        raise ValueError("No signature detected in the image.")

    x, y, w, h = cv2.boundingRect(points)

    # Add 8-pixel margin while staying inside image boundaries
    x1 = max(0, x - CROP_MARGIN)
    y1 = max(0, y - CROP_MARGIN)
    x2 = min(image.shape[1], x + w + CROP_MARGIN)
    y2 = min(image.shape[0], y + h + CROP_MARGIN)

    cropped = binary[y1:y2, x1:x2]

    # 5. Resize while preserving aspect ratio
    crop_height, crop_width = cropped.shape

    scale = min(
        IMAGE_WIDTH / crop_width,
        IMAGE_HEIGHT / crop_height
    )

    new_width = max(1, int(round(crop_width * scale)))
    new_height = max(1, int(round(crop_height * scale)))

    resized = cv2.resize(
        cropped,
        (new_width, new_height),
        interpolation=cv2.INTER_AREA
    )

    # 6. Add white padding
    canvas = np.full(
        (IMAGE_HEIGHT, IMAGE_WIDTH),
        255,
        dtype=np.uint8
    )

    x_offset = (IMAGE_WIDTH - new_width) // 2
    y_offset = (IMAGE_HEIGHT - new_height) // 2

    # Convert inverted threshold image back to dark ink
    # on a white background.
    resized = 255 - resized

    canvas[
        y_offset:y_offset + new_height,
        x_offset:x_offset + new_width
    ] = resized

    # 7. Normalize pixel values to [0, 1]
    normalized = canvas.astype(np.float32) / 255.0

    # Convert to PyTorch tensor: (1, 155, 220)
    tensor = torch.from_numpy(normalized).unsqueeze(0)

    return tensor


if __name__ == "__main__":
    print("Preprocessing module loaded successfully.")
    