
import cv2
import numpy as np
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "raw" / "shoe_02.jpg"
OUTPUT = BASE_DIR / "data" / "processed"
RESULTS = BASE_DIR / "results"

OUTPUT.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(parents=True, exist_ok=True)

# Load shoe image
image = cv2.imread(str(INPUT))
print("Image loaded, starting processing...", flush=True)

if image is None:
    raise FileNotFoundError(f"Image not found: {INPUT}")

# Resize large images to speed up GrabCut
max_size = 800
height, width = image.shape[:2]

scale = min(1.0, max_size / max(height, width))

if scale < 1.0:
    image = cv2.resize(
        image,
        None,
        fx=scale,
        fy=scale,
        interpolation=cv2.INTER_AREA
    )

print("Image resized to:", image.shape[:2], flush=True)
height, width = image.shape[:2]

# Define the region containing the shoe
margin_x = int(width * 0.05)
margin_y = int(height * 0.05)

rect = (
    margin_x,
    margin_y,
    width - 2 * margin_x,
    height - 2 * margin_y
)

# Initialize GrabCut
mask = np.zeros((height, width), np.uint8)
bg_model = np.zeros((1, 65), np.float64)
fg_model = np.zeros((1, 65), np.float64)

cv2.grabCut(
    image, mask, rect,
    bg_model, fg_model,
    5, cv2.GC_INIT_WITH_RECT
)

# Extract foreground
binary_mask = np.where(
    (mask == 2) | (mask == 0), 0, 255
).astype(np.uint8)

# Slightly shrink the mask to reduce background artifacts
kernel = np.ones((3, 3), np.uint8)
binary_mask = cv2.erode(binary_mask, kernel, iterations=1)

# Replace background with white
result = np.full_like(image, 255)
result[binary_mask == 255] = image[binary_mask == 255]

# Save outputs
cv2.imwrite(str(OUTPUT / "shoe_02_mask.png"), binary_mask)
cv2.imwrite(str(OUTPUT / "shoe_02_processed.png"), result)

comparison = np.hstack((image, result))
cv2.imwrite(str(RESULTS / "before_after_02.png"), comparison)

print("Segmentation completed successfully!")
