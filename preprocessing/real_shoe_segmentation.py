
from pathlib import Path
import json
import cv2
import numpy as np
from ultralytics import SAM

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID

IMAGE_PATH = INPUT_DIR / "gige2_20261117_123006.jpg"
DETECTIONS_PATH = OUTPUT_DIR / "gige2_detections.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load original camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

# Load saved YOLO-World detections
with open(DETECTIONS_PATH, "r", encoding="utf-8") as file:
    detection_data = json.load(file)

detections = detection_data["detections"]

if not detections:
    raise RuntimeError("No shoe detections available")

# Select the detection with the highest confidence
selected = max(
    detections,
    key=lambda item: item["confidence"]
)

detection_id = selected["detection_id"]
confidence = selected["confidence"]

x1, y1, x2, y2 = selected["bbox_xyxy_original_px"]

print(f"Selected detection: {detection_id}")
print(f"Confidence: {confidence:.4f}")
print(f"Bounding box: {[x1, y1, x2, y2]}")

# Add padding around the detected shoe
height, width = image.shape[:2]

padding_x = round((x2 - x1) * 0.30)
padding_y = round((y2 - y1) * 0.30)

crop_x1 = max(0, x1 - padding_x)
crop_y1 = max(0, y1 - padding_y)
crop_x2 = min(width, x2 + padding_x)
crop_y2 = min(height, y2 + padding_y)

crop = image[crop_y1:crop_y2, crop_x1:crop_x2]

if crop.size == 0:
    raise RuntimeError("The selected crop is empty")

# Resize the crop for MobileSAM
crop_height, crop_width = crop.shape[:2]

scale = min(1024 / max(crop_width, crop_height), 1.0)

preview = cv2.resize(
    crop,
    (
        round(crop_width * scale),
        round(crop_height * scale)
    ),
    interpolation=cv2.INTER_AREA
)

# Convert the original bounding box to crop coordinates
box = [
    round((x1 - crop_x1) * scale),
    round((y1 - crop_y1) * scale),
    round((x2 - crop_x1) * scale),
    round((y2 - crop_y1) * scale)
]

print("Loading MobileSAM...", flush=True)
model = SAM("mobile_sam.pt")

# Segment the detected shoe using a bounding box
print("Running instance segmentation...", flush=True)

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

# Extract the first predicted mask
mask = result.masks.data[0].cpu().numpy()

# Resize mask to the original crop resolution
mask = cv2.resize(
    mask,
    (crop_width, crop_height),
    interpolation=cv2.INTER_NEAREST
)

mask = (mask > 0.5).astype(np.uint8) * 255

# Save the binary segmentation mask
mask_path = OUTPUT_DIR / "gige2_shoe_001_mask.png"
cv2.imwrite(str(mask_path), mask)

# Create a transparent shoe cutout
cutout = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
cutout[:, :, 3] = mask

cutout_path = OUTPUT_DIR / "gige2_shoe_001_cutout.png"
cv2.imwrite(str(cutout_path), cutout)

# Create a colored segmentation preview
overlay = crop.copy()

green = np.array([0, 180, 0], dtype=np.float32)

overlay[mask > 0] = (
    0.6 * overlay[mask > 0]
    + 0.4 * green
).astype(np.uint8)

preview_path = OUTPUT_DIR / "gige2_shoe_001_segmentation.jpg"
cv2.imwrite(str(preview_path), overlay)

print("\nInstance segmentation completed!")
print(f"Mask saved: {mask_path}")
print(f"Cutout saved: {cutout_path}")
print(f"Preview saved: {preview_path}")
