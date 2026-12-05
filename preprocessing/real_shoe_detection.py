
from pathlib import Path
import argparse
import json
import cv2
from ultralytics import YOLOWorld

# Command-line arguments
parser = argparse.ArgumentParser(
    description="AFIS Multi-Camera Shoe Detection"
)

parser.add_argument(
    "--camera",
    required=True,
    choices=["cam0", "cam1", "gige1", "gige2", "gige3"]
)

args = parser.parse_args()
camera_id = args.camera

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"
TIMESTAMP = "20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = INPUT_DIR / f"{camera_id}_{TIMESTAMP}.jpg"
CAMERA_JSON_PATH = INPUT_DIR / f"{camera_id}_{TIMESTAMP}.json"

# Load camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

height, width = image.shape[:2]

# Load camera metadata
with open(CAMERA_JSON_PATH, "r", encoding="utf-8") as file:
    camera_metadata = json.load(file)

if camera_metadata.get("camera") != camera_id:
    raise ValueError("Camera metadata does not match camera ID")

print(f"Camera: {camera_id}")
print(f"Original resolution: {width} x {height}")

# Resize image for faster detection
MAX_DIMENSION = 1600

scale = min(
    MAX_DIMENSION / max(width, height),
    1.0
)

preview = cv2.resize(
    image,
    (round(width * scale), round(height * scale)),
    interpolation=cv2.INTER_AREA
)

print(
    f"Detection resolution: "
    f"{preview.shape[1]} x {preview.shape[0]}"
)

# Load YOLO-World
print("Loading YOLO-World...", flush=True)

model = YOLOWorld("yolov8s-world.pt")
model.set_classes(["shoe"])

# Run shoe detection
print("Detecting shoes...", flush=True)

results = model.predict(
    source=preview,
    conf=0.12,
    iou=0.45,
    imgsz=960,
    device="cpu",
    max_det=100,
    verbose=False
)

result = results[0]

# Convert detections to original image coordinates
detections = []

for box in result.boxes:
    confidence = float(box.conf[0])

    x1, y1, x2, y2 = box.xyxy[0].cpu().tolist()

    original_box = [
        max(0, min(width, round(x1 / scale))),
        max(0, min(height, round(y1 / scale))),
        max(0, min(width, round(x2 / scale))),
        max(0, min(height, round(y2 / scale)))
    ]

    detections.append({
        "confidence": round(confidence, 4),
        "bbox_xyxy_original_px": original_box
    })

# Sort detections by confidence
detections.sort(
    key=lambda item: item["confidence"],
    reverse=True
)

# Assign camera-specific detection IDs
for index, detection in enumerate(detections, start=1):
    detection["detection_id"] = (
        f"{camera_id}_shoe_{index:03d}"
    )
    detection["class"] = "shoe"

# Prepare detection metadata
detection_metadata = {
    "scan_id": SCAN_ID,
    "camera_id": camera_id,
    "image_file": IMAGE_PATH.name,
    "original_resolution_px": [width, height],
    "detection_model": "yolov8s-world.pt",
    "confidence_threshold": 0.12,
    "coordinate_system": "original_image_pixels",
    "detection_count": len(detections),
    "detections": detections
}

# Save detections to JSON
json_path = OUTPUT_DIR / f"{camera_id}_detections.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(detection_metadata, file, indent=4)

# Save detection preview
annotated = result.plot()

preview_path = OUTPUT_DIR / f"{camera_id}_detection_preview.jpg"

if not cv2.imwrite(str(preview_path), annotated):
    raise RuntimeError("Failed to save detection preview")

print("\nAFIS Shoe Detection completed!")
print(f"Camera: {camera_id}")
print(f"Detected shoe candidates: {len(detections)}")
print(f"Detection metadata saved: {json_path}")
print(f"Preview saved: {preview_path}")
