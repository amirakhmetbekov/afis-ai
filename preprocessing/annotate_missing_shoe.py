
from pathlib import Path
import cv2
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"
CAMERA_ID = "gige3"
TIMESTAMP = "20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = INPUT_DIR / f"{CAMERA_ID}_{TIMESTAMP}.jpg"

# Load the original camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

height, width = image.shape[:2]

# Resize the image for interactive annotation
scale = min(1600 / max(width, height), 1.0)

preview = cv2.resize(
    image,
    (round(width * scale), round(height * scale)),
    interpolation=cv2.INTER_AREA
)

print("Select the bright yellow shoe near the bottom center.")
print("Draw a rectangle around the entire shoe.")
print("Press ENTER to confirm or ESC to cancel.")

# Select the missing shoe
x, y, box_width, box_height = cv2.selectROI(
    "AFIS Manual Shoe Annotation",
    preview,
    showCrosshair=True,
    fromCenter=False
)

cv2.destroyAllWindows()

if box_width == 0 or box_height == 0:
    raise RuntimeError("No bounding box selected")

# Convert coordinates to the original image resolution
x1 = max(0, round(x / scale))
y1 = max(0, round(y / scale))
x2 = min(width, round((x + box_width) / scale))
y2 = min(height, round((y + box_height) / scale))

original_box = [x1, y1, x2, y2]

# Store the manual annotation separately
annotation = {
    "scan_id": SCAN_ID,
    "camera_id": CAMERA_ID,
    "detection_id": "gige3_manual_001",
    "class": "shoe",
    "description": "bright yellow sneaker",
    "annotation_method": "manual_bounding_box",
    "bbox_xyxy_original_px": original_box,
    "coordinate_system": "original_image_pixels",
    "matching_status": "pending_validation"
}

json_path = OUTPUT_DIR / "gige3_manual_yellow_annotation.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(annotation, file, indent=4)

# Save a preview with the annotated bounding box
cv2.rectangle(
    preview,
    (x, y),
    (x + box_width, y + box_height),
    (0, 255, 0),
    3
)

cv2.putText(
    preview,
    "gige3_manual_001",
    (x, max(25, y - 10)),
    cv2.FONT_HERSHEY_SIMPLEX,
    0.8,
    (0, 255, 0),
    2
)

preview_path = OUTPUT_DIR / "gige3_manual_yellow_preview.jpg"

if not cv2.imwrite(str(preview_path), preview):
    raise RuntimeError("Failed to save annotation preview")

print("\nManual annotation completed!")
print(f"Bounding box: {original_box}")
print(f"JSON saved: {json_path}")
print(f"Preview saved: {preview_path}")
