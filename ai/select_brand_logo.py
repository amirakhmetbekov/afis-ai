
from pathlib import Path
import cv2
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"

DATA_DIR = (
    BASE_DIR / "data" / "processed" /
    "real_scans" / SCAN_ID
)

INPUT_PATH = (
    DATA_DIR / "gige1_standard_top5" /
    "gige1_shoe_004_cutout.png"
)

OUTPUT_PATH = DATA_DIR / "shoe_001_brand_logo.png"
METADATA_PATH = DATA_DIR / "shoe_001_brand_logo_roi.json"

# Load the shoe cutout
image = cv2.imread(str(INPUT_PATH), cv2.IMREAD_UNCHANGED)

if image is None:
    raise FileNotFoundError(f"Image not found: {INPUT_PATH}")

# Composite transparent pixels onto a white background
if image.ndim == 3 and image.shape[2] == 4:
    alpha = image[:, :, 3:4].astype("float32") / 255.0
    rgb = image[:, :, :3].astype("float32")

    image = (
        rgb * alpha + 255.0 * (1.0 - alpha)
    ).astype("uint8")

height, width = image.shape[:2]

# Resize the preview for interactive selection
scale = min(1100 / max(width, height), 1.0)

preview = cv2.resize(
    image,
    (round(width * scale), round(height * scale)),
    interpolation=cv2.INTER_AREA
)

print("Select the New Balance logo on the shoe.")
print("Include a small margin around the logo.")
print("Press ENTER to confirm or ESC to cancel.")

# Select the logo region
x, y, roi_width, roi_height = cv2.selectROI(
    "AFIS Brand Logo Selection",
    preview,
    showCrosshair=True,
    fromCenter=False
)

cv2.destroyAllWindows()

if roi_width == 0 or roi_height == 0:
    raise RuntimeError("No logo region selected")

# Convert the selection to original image coordinates
x1 = max(0, round(x / scale))
y1 = max(0, round(y / scale))
x2 = min(width, round((x + roi_width) / scale))
y2 = min(height, round((y + roi_height) / scale))

# Extract and save the selected logo region
logo = image[y1:y2, x1:x2]

if logo.size == 0:
    raise RuntimeError("Selected logo region is empty")

if not cv2.imwrite(str(OUTPUT_PATH), logo):
    raise RuntimeError("Failed to save logo image")

# Save the manually selected logo coordinates
metadata = {
    "shoe_id": "shoe_001",
    "camera_id": "gige1",
    "source_image": INPUT_PATH.name,
    "logo_image": OUTPUT_PATH.name,
    "bbox_xyxy_px": [x1, y1, x2, y2],
    "selection_method": "manual_logo_roi",
    "ground_truth_brand": "New Balance",
    "recognition_status": "not_tested"
}

with open(METADATA_PATH, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nBrand logo selection completed!")
print(f"Logo image saved: {OUTPUT_PATH}")
print(f"Metadata saved: {METADATA_PATH}")
