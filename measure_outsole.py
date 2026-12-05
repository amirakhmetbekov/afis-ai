
from pathlib import Path
import cv2
import numpy as np
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = (
    BASE_DIR / "data" / "processed" /
    "multiview" / "shoe_001"
)

INPUT = DATA_DIR / "bottom_cleaned_final.png"
OUTPUT_IMAGE = DATA_DIR / "outsole_measurement_preview.png"
OUTPUT_JSON = DATA_DIR / "outsole_measurements.json"

# Load the transparent outsole image
image = cv2.imread(str(INPUT), cv2.IMREAD_UNCHANGED)

if image is None:
    raise FileNotFoundError(f"Image not found: {INPUT}")

if image.ndim != 3 or image.shape[2] != 4:
    raise ValueError("Expected an image with an alpha channel")

# Extract the segmentation mask
alpha = image[:, :, 3]
mask = (alpha >= 128).astype(np.uint8) * 255

# Find external contours
contours, _ = cv2.findContours(
    mask,
    cv2.RETR_EXTERNAL,
    cv2.CHAIN_APPROX_SIMPLE
)

if not contours:
    raise RuntimeError("No outsole contour detected")

# Select the largest contour
shoe_contour = max(contours, key=cv2.contourArea)

# Calculate a minimum-area rotated rectangle
rect = cv2.minAreaRect(shoe_contour)
box = cv2.boxPoints(rect)
box = np.int32(box)

rect_width, rect_height = rect[1]

length_px = max(rect_width, rect_height)
width_px = min(rect_width, rect_height)

# Draw the detected outsole boundary
preview = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)

cv2.drawContours(
    preview,
    [shoe_contour],
    -1,
    (0, 255, 0),
    2
)

cv2.drawContours(
    preview,
    [box],
    0,
    (0, 0, 255),
    3
)

cv2.imwrite(str(OUTPUT_IMAGE), preview)

# Store image-space dimensions
metadata = {
    "shoe_id": "shoe_001",
    "view": "bottom",
    "measurement_method": "rotated_bounding_rectangle",
    "outsole_length_px": round(length_px, 2),
    "outsole_width_px": round(width_px, 2),
    "physical_length_cm": None,
    "physical_width_cm": None,
    "measurement_status": "pixel_measurement_only"
}

with open(OUTPUT_JSON, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\n=== AFIS OUTSOLE MEASUREMENT ===")
print(f"Outsole length: {length_px:.2f} px")
print(f"Outsole width: {width_px:.2f} px")
print(f"Preview saved: {OUTPUT_IMAGE}")
print(f"Metadata saved: {OUTPUT_JSON}")
