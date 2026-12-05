
from pathlib import Path
import json
import cv2
from ultralytics import YOLOWorld

BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"
CAMERA_ID = "gige3"
TIMESTAMP = "20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = INPUT_DIR / f"{CAMERA_ID}_{TIMESTAMP}.jpg"

TILE_SIZE = 1600
OVERLAP = 250
CONFIDENCE = 0.12
NMS_THRESHOLD = 0.45

image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

height, width = image.shape[:2]

print(f"Camera: {CAMERA_ID}")
print(f"Original resolution: {width} x {height}")

# Generate tile positions with overlap
def tile_positions(length, tile_size, overlap):
    if length <= tile_size:
        return [0]

    step = tile_size - overlap
    positions = list(range(0, length - tile_size + 1, step))
    final_position = length - tile_size

    if positions[-1] != final_position:
        positions.append(final_position)

    return positions


# Calculate intersection over union
def calculate_iou(box_a, box_b):
    ax1, ay1, ax2, ay2 = box_a
    bx1, by1, bx2, by2 = box_b

    x1 = max(ax1, bx1)
    y1 = max(ay1, by1)
    x2 = min(ax2, bx2)
    y2 = min(ay2, by2)

    intersection = max(0, x2 - x1) * max(0, y2 - y1)

    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)

    union = area_a + area_b - intersection

    return intersection / union if union > 0 else 0.0


# Remove duplicate detections across tiles
def non_max_suppression(detections, threshold):
    sorted_detections = sorted(
        detections,
        key=lambda item: item["confidence"],
        reverse=True
    )

    kept = []

    for detection in sorted_detections:
        is_duplicate = any(
            calculate_iou(
                detection["bbox_xyxy_original_px"],
                existing["bbox_xyxy_original_px"]
            ) > threshold
            for existing in kept
        )

        if not is_duplicate:
            kept.append(detection)

    return kept


# Load YOLO-World once
print("Loading YOLO-World...", flush=True)

model = YOLOWorld("yolov8s-world.pt")
model.set_classes(["shoe"])

x_positions = tile_positions(width, TILE_SIZE, OVERLAP)
y_positions = tile_positions(height, TILE_SIZE, OVERLAP)

total_tiles = len(x_positions) * len(y_positions)

print(f"Processing {total_tiles} tiles...", flush=True)

all_detections = []
tile_number = 0

for y in y_positions:
    for x in x_positions:
        tile_number += 1

        tile = image[
            y:min(y + TILE_SIZE, height),
            x:min(x + TILE_SIZE, width)
        ]

        print(
            f"Tile {tile_number}/{total_tiles}",
            flush=True
        )

        results = model.predict(
            source=tile,
            conf=CONFIDENCE,
            iou=0.45,
            imgsz=960,
            device="cpu",
            max_det=100,
            verbose=False
        )

        for box in results[0].boxes:
            confidence = float(box.conf[0])
            x1, y1, x2, y2 = box.xyxy[0].cpu().tolist()

            original_box = [
                max(0, min(width, round(x1 + x))),
                max(0, min(height, round(y1 + y))),
                max(0, min(width, round(x2 + x))),
                max(0, min(height, round(y2 + y)))
            ]

            all_detections.append({
                "confidence": round(confidence, 4),
                "bbox_xyxy_original_px": original_box
            })

print(f"\nRaw detections: {len(all_detections)}")

# Merge overlapping detections
detections = non_max_suppression(
    all_detections,
    NMS_THRESHOLD
)

for index, detection in enumerate(detections, start=1):
    detection["detection_id"] = (
        f"{CAMERA_ID}_shoe_{index:03d}"
    )
    detection["class"] = "shoe"

print(f"Detections after NMS: {len(detections)}")

# Save detection metadata
metadata = {
    "scan_id": SCAN_ID,
    "camera_id": CAMERA_ID,
    "detection_method": "tiled_yolo_world",
    "model": "yolov8s-world.pt",
    "original_resolution_px": [width, height],
    "tile_size_px": TILE_SIZE,
    "overlap_px": OVERLAP,
    "confidence_threshold": CONFIDENCE,
    "detection_count": len(detections),
    "detections": detections
}

json_path = OUTPUT_DIR / f"{CAMERA_ID}_tiled_detections.json"

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

# Create a scaled detection preview
preview_scale = min(1600 / max(width, height), 1.0)

preview = cv2.resize(
    image,
    (
        round(width * preview_scale),
        round(height * preview_scale)
    ),
    interpolation=cv2.INTER_AREA
)

for detection in detections:
    x1, y1, x2, y2 = detection["bbox_xyxy_original_px"]

    start = (
        round(x1 * preview_scale),
        round(y1 * preview_scale)
    )

    end = (
        round(x2 * preview_scale),
        round(y2 * preview_scale)
    )

    cv2.rectangle(preview, start, end, (0, 255, 0), 2)

    label = f"{detection['confidence']:.2f}"

    cv2.putText(
        preview,
        label,
        (start[0], max(15, start[1] - 5)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        2
    )

preview_path = OUTPUT_DIR / f"{CAMERA_ID}_tiled_preview.jpg"

cv2.imwrite(str(preview_path), preview)

print("\nTiled shoe detection completed!")
print(f"JSON saved: {json_path}")
print(f"Preview saved: {preview_path}")
