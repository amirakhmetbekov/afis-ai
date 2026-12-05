
from pathlib import Path
import cv2
import numpy as np

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed" / "multiview" / "shoe_001"

# Start with views containing unwanted objects
VIEWS = ["top", "bottom"]

for view in VIEWS:
    input_path = DATA_DIR / f"{view}_cutout.png"
    output_path = DATA_DIR / f"{view}_cleaned.png"

    image = cv2.imread(str(input_path), cv2.IMREAD_UNCHANGED)

    if image is None or image.shape[2] != 4:
        raise ValueError(f"Invalid RGBA image: {input_path}")

    # Extract the original alpha channel
    alpha = image[:, :, 3]

    # Create a binary foreground mask
    binary = (alpha >= 128).astype(np.uint8)

    # Find connected foreground components
    count, labels, stats, centroids = (
        cv2.connectedComponentsWithStats(
            binary,
            connectivity=8
        )
    )

    if count <= 1:
        print(f"{view}: No foreground detected")
        continue

    # Find the largest foreground component
    largest_label = 1 + np.argmax(
        stats[1:, cv2.CC_STAT_AREA]
    )

    # Preserve the largest component only
    largest_mask = (labels == largest_label).astype(np.uint8)

    # Preserve antialiased edges
    largest_mask = cv2.dilate(
        largest_mask,
        np.ones((3, 3), np.uint8),
        iterations=1
    )

    # Apply the cleaned mask to transparency
    cleaned = image.copy()
    cleaned[:, :, 3] = alpha * largest_mask

    cv2.imwrite(str(output_path), cleaned)

    print(f"{view}: Cleaned image saved")
    print(f"Output: {output_path}")

print("\nMask cleaning completed!")
