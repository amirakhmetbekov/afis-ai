
from pathlib import Path
import cv2
import numpy as np

# Project directories
BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "data" / "processed" / "shoe_02_final.png"
OUTPUT_DIR = BASE_DIR / "results"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load the original image with transparency
image = cv2.imread(str(INPUT_PATH), cv2.IMREAD_UNCHANGED)

if image is None:
    raise FileNotFoundError(f"Image not found: {INPUT_PATH}")

# Ensure the image has an alpha channel
if image.ndim == 2:
    image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGRA)
elif image.shape[2] == 3:
    image = cv2.cvtColor(image, cv2.COLOR_BGR2BGRA)

height, width = image.shape[:2]

print(f"Original image size: {width} x {height}")


def save_cutout(mask_filename, output_filename):
    # Load the segmentation mask
    mask_path = OUTPUT_DIR / mask_filename
    mask = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)

    if mask is None:
        raise FileNotFoundError(f"Mask not found: {mask_path}")

    print(f"\nProcessing: {mask_filename}")
    print(f"Original mask size: {mask.shape[1]} x {mask.shape[0]}")

    # Convert the mask to binary
    _, mask = cv2.threshold(
        mask, 127, 255, cv2.THRESH_BINARY
    )

    # Apply minor morphological cleanup
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(
        mask,
        cv2.MORPH_CLOSE,
        kernel,
        iterations=1
    )

    # Resize the mask to match the original image
    if mask.shape[:2] != image.shape[:2]:
        mask = cv2.resize(
            mask,
            (width, height),
            interpolation=cv2.INTER_NEAREST
        )

    print(f"Resized mask: {mask.shape[1]} x {mask.shape[0]}")

    # Preserve the original transparency
    original_alpha = image[:, :, 3]
    final_alpha = cv2.bitwise_and(original_alpha, mask)

    # Find the visible object boundaries
    ys, xs = np.where(final_alpha > 0)

    if len(xs) == 0:
        print(f"No object detected in {mask_filename}")
        return

    # Create a transparent cutout
    cutout = image.copy()
    cutout[:, :, 3] = final_alpha

    # Calculate the bounding box with padding
    padding = 20

    x1 = max(0, int(xs.min()) - padding)
    x2 = min(width, int(xs.max()) + padding + 1)
    y1 = max(0, int(ys.min()) - padding)
    y2 = min(height, int(ys.max()) + padding + 1)

    # Crop the object
    cropped = cutout[y1:y2, x1:x2]

    # Save the transparent PNG
    output_path = OUTPUT_DIR / output_filename

    success = cv2.imwrite(str(output_path), cropped)

    if not success:
        raise RuntimeError(f"Failed to save: {output_path}")

    print(f"Saved: {output_path}")
    print(f"Cutout size: {cropped.shape[1]} x {cropped.shape[0]}")


# Save each shoe separately
save_cutout(
    "shoe_1_box_mask.png",
    "back_shoe_cutout.png"
)

save_cutout(
    "shoe_2_box_mask.png",
    "front_shoe_cutout.png"
)

print("\nBoth shoe cutouts have been processed!")
