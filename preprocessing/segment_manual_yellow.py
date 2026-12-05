
from pathlib import Path
import json
import cv2
import numpy as np
from ultralytics import SAM

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"
CAMERA_ID = "gige3"
TIMESTAMP = "20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID
)

IMAGE_PATH = INPUT_DIR / f"{CAMERA_ID}_{TIMESTAMP}.jpg"
ANNOTATION_PATH = OUTPUT_DIR / "gige3_manual_yellow_annotation.json"

# Load original camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

# Load manual bounding box annotation
with open(ANNOTATION_PATH, "r", encoding="utf-8") as file:
    annotation = json.load(file)

detection_id = annotation["detection_id"]
x1, y1, x2, y2 = annotation["bbox_xyxy_original_px"]

height, width = image.shape[:2]

if not (0 <= x1 < x2 <= width and 0 <= y1 < y2 <= height):
    raise ValueError("Invalid bounding box coordinates")

print(f"Selected object: {detection_id}")
print(f"Bounding box: {[x1, y1, x2, y2]}")

# Expand the crop around the manually selected shoe
pad_x = round((x2 - x1) * 0.50)
pad_y = round((y2 - y1) * 0.50)

cx1 = max(0, x1 - pad_x)
cy1 = max(0, y1 - pad_y)
cx2 = min(width, x2 + pad_x)
cy2 = min(height, y2 + pad_y)

crop = image[cy1:cy2, cx1:cx2]

if crop.size == 0:
    raise RuntimeError("Empty image crop")

crop_height, crop_width = crop.shape[:2]

# Resize crop for MobileSAM inference
scale = min(1024 / max(crop_width, crop_height), 1.0)

preview = cv2.resize(
    crop,
    (
        max(1, round(crop_width * scale)),
        max(1, round(crop_height * scale))
    ),
    interpolation=cv2.INTER_AREA
)

# Transform bounding box into crop coordinates
box = [
    round((x1 - cx1) * scale),
    round((y1 - cy1) * scale),
    round((x2 - cx1) * scale),
    round((y2 - cy1) * scale)
]

# Load MobileSAM
print("Loading MobileSAM...", flush=True)
model = SAM("mobile_sam.pt")

# Segment the manually selected shoe
print("Segmenting yellow shoe...", flush=True)

results = model.predict(
    source=preview,
    bboxes=[box],
    imgsz=1024,
    device="cpu",
    verbose=False
)

result = results[0]

if result.masks is None or len(result.masks.data) == 0:
    raise RuntimeError("MobileSAM did not generate a mask")

# Extract segmentation mask
mask = result.masks.data[0].cpu().numpy()

# Restore original crop resolution
mask = cv2.resize(
    mask,
    (crop_width, crop_height),
    interpolation=cv2.INTER_NEAREST
)

mask = (mask > 0.5).astype(np.uint8) * 255

# Save binary mask
mask_path = OUTPUT_DIR / f"{detection_id}_mask.png"
cv2.imwrite(str(mask_path), mask)

# Save transparent shoe cutout
cutout = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
cutout[:, :, 3] = mask

cutout_path = OUTPUT_DIR / f"{detection_id}_cutout.png"
cv2.imwrite(str(cutout_path), cutout)

# Create a segmentation preview
overlay = crop.copy()
green = np.array([0, 180, 0], dtype=np.float32)

overlay[mask > 0] = (
    0.6 * overlay[mask > 0]
    + 0.4 * green
).astype(np.uint8)

preview_path = OUTPUT_DIR / f"{detection_id}_segmentation.jpg"
cv2.imwrite(str(preview_path), overlay)

# Save processing metadata
metadata = {
    "scan_id": SCAN_ID,
    "camera_id": CAMERA_ID,
    "detection_id": detection_id,
    "annotation_method": "manual_bounding_box",
    "segmentation_model": "mobile_sam.pt",
    "bbox_xyxy_original_px": [x1, y1, x2, y2],
    "crop_bbox_xyxy_original_px": [cx1, cy1, cx2, cy2],
    "mask_file": mask_path.name,
    "cutout_file": cutout_path.name,
    "segmentation_status": "generated_not_validated"
}

metadata_path = OUTPUT_DIR / f"{detection_id}_metadata.json"

with open(metadata_path, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nManual shoe segmentation completed!")
print(f"Mask saved: {mask_path}")
print(f"Cutout saved: {cutout_path}")
print(f"Preview saved: {preview_path}")
print(f"Metadata saved: {metadata_path}")
