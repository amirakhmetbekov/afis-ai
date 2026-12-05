
from pathlib import Path
import cv2
import json

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID

IMAGE_PATH = INPUT_DIR / "gige3_20261117_123006.jpg"
JSON_PATH = OUTPUT_DIR / "gige3_tiled_detections.json"
OUTPUT_PATH = OUTPUT_DIR / "gige3_detection_ids.jpg"

# Load the original camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

# Load detection metadata
with open(JSON_PATH, "r", encoding="utf-8") as file:
    data = json.load(file)

detections = data["detections"]

# Resize the image for easier inspection
height, width = image.shape[:2]
scale = min(2200 / max(width, height), 1.0)

preview = cv2.resize(
    image,
    (round(width * scale), round(height * scale)),
    interpolation=cv2.INTER_AREA
)

# Draw detection IDs and bounding boxes
for detection in detections:
    detection_id = detection["detection_id"]
    confidence = detection["confidence"]

    x1, y1, x2, y2 = detection["bbox_xyxy_original_px"]

    pt1 = (round(x1 * scale), round(y1 * scale))
    pt2 = (round(x2 * scale), round(y2 * scale))

    # Use the numeric suffix as the display label
    short_id = detection_id.split("_")[-1]
    label = f"#{short_id} ({confidence:.2f})"

    cv2.rectangle(
        preview,
        pt1,
        pt2,
        (0, 255, 0),
        2
    )

    label_y = max(20, pt1[1] - 6)

    cv2.putText(
        preview,
        label,
        (pt1[0], label_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 0, 0),
        4
    )

    cv2.putText(
        preview,
        label,
        (pt1[0], label_y),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (0, 255, 0),
        2
    )

# Save the annotated image
if not cv2.imwrite(str(OUTPUT_PATH), preview):
    raise RuntimeError("Failed to save detection ID preview")

print("Detection ID visualization completed!")
print(f"Detections displayed: {len(detections)}")
print(f"Saved: {OUTPUT_PATH}")
