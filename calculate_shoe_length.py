
from pathlib import Path
from PIL import Image
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = (
    BASE_DIR / "data" / "processed" /
    "multiview" / "shoe_001"
)

MASK_PATH = DATA_DIR / "measurement_shoe_mask.png"
SCALE_PATH = DATA_DIR / "measurement_scale.json"
OUTPUT_PATH = DATA_DIR / "shoe_dimensions.json"

# Load the ruler calibration
with open(SCALE_PATH, "r", encoding="utf-8") as file:
    calibration = json.load(file)

pixels_per_cm = calibration["pixels_per_cm"]

if pixels_per_cm <= 0:
    raise ValueError("Invalid calibration scale")

# Load the shoe segmentation mask
mask = Image.open(MASK_PATH).convert("L")

# Find the shoe boundaries
bbox = mask.point(
    lambda pixel: 255 if pixel >= 128 else 0
).getbbox()

if bbox is None:
    raise RuntimeError("No shoe detected in the mask")

x1, y1, x2, y2 = bbox

# Calculate image-space dimensions
width_px = x2 - x1
length_px = y2 - y1

# Convert pixels to approximate centimeters
length_cm = length_px / pixels_per_cm
width_cm = width_px / pixels_per_cm

# Prepare measurement metadata
measurements = {
    "shoe_id": "shoe_001",
    "measurement_method": "top_view_ruler_scale",
    "pixels_per_cm": pixels_per_cm,
    "bounding_box_px": [x1, y1, x2, y2],
    "length_px": length_px,
    "width_px": width_px,
    "estimated_length_cm": round(length_cm, 2),
    "estimated_width_cm": round(width_cm, 2),
    "measurement_type": "approximate",
    "camera_geometry_corrected": False
}

# Save measurement results
with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(measurements, file, indent=4)

print("\n=== AFIS SHOE DIMENSION ESTIMATION ===")
print(f"Scale: {pixels_per_cm:.4f} px/cm")
print(f"Shoe length: {length_px} px")
print(f"Shoe width: {width_px} px")
print(f"Estimated length: {length_cm:.2f} cm")
print(f"Estimated width: {width_cm:.2f} cm")
print(f"\nSaved: {OUTPUT_PATH}")
