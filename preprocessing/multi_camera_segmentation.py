
from pathlib import Path
import argparse
import json

import cv2
import numpy as np
from ultralytics import SAM

# Parse command-line arguments
parser = argparse.ArgumentParser(
    description="AFIS Multi-Camera Instance Segmentation"
)

parser.add_argument(
    "--camera",
    required=True,
    choices=["cam0", "cam1", "gige1", "gige2", "gige3"]
)

parser.add_argument(
    "--max-shoes",
    type=int,
    default=5
)

args = parser.parse_args()

if args.max_shoes < 1:
    raise ValueError("--max-shoes must be at least 1")

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"
TIMESTAMP = "20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
PROCESSED_DIR = (
    BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID
)

camera_id = args.camera

IMAGE_PATH = INPUT_DIR / f"{camera_id}_{TIMESTAMP}.jpg"

# Prefer tiled detections when available
tiled_json = PROCESSED_DIR / f"{camera_id}_tiled_detections.json"
standard_json = PROCESSED_DIR / f"{camera_id}_detections.json"

if tiled_json.exists():
    DETECTIONS_PATH = tiled_json
    detection_method = "tiled"
elif standard_json.exists():
    DETECTIONS_PATH = standard_json
    detection_method = "standard"
else:
    raise FileNotFoundError(
        f"No detection JSON found for {camera_id}"
    )

OUTPUT_DIR = (
    PROCESSED_DIR /
    f"{camera_id}_{detection_method}_top{args.max_shoes}"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

image_height, image_width = image.shape[:2]

# Load detection metadata
with open(DETECTIONS_PATH, "r", encoding="utf-8") as file:
    detection_data = json.load(file)

if detection_data.get("camera_id") != camera_id:
    raise ValueError("Detection JSON camera ID mismatch")

detections = sorted(
    detection_data["detections"],
    key=lambda item: item["confidence"],
    reverse=True
)[:args.max_shoes]

print(f"Camera: {camera_id}")
print(f"Detection method: {detection_method}")
print(f"Selected candidates: {len(detections)}")

# Load the segmentation model once
print("Loading MobileSAM...", flush=True)
model = SAM("mobile_sam.pt")

tiles = []
processed = []

for detection in detections:
    detection_id = detection["detection_id"]
    confidence = detection["confidence"]

    x1, y1, x2, y2 = detection["bbox_xyxy_original_px"]

    if x2 <= x1 or y2 <= y1:
        print(f"Skipped invalid box: {detection_id}")
        continue

    print(f"Segmenting {detection_id}...", flush=True)

    # Expand the bounding box to include surrounding pixels
    pad_x = round((x2 - x1) * 0.30)
    pad_y = round((y2 - y1) * 0.30)

    cx1 = max(0, x1 - pad_x)
    cy1 = max(0, y1 - pad_y)
    cx2 = min(image_width, x2 + pad_x)
    cy2 = min(image_height, y2 + pad_y)

    crop = image[cy1:cy2, cx1:cx2]

    if crop.size == 0:
        print(f"Skipped empty crop: {detection_id}")
        continue

    crop_height, crop_width = crop.shape[:2]

    # Resize the crop for MobileSAM
    scale = min(
        1024 / max(crop_width, crop_height),
        1.0
    )

    preview = cv2.resize(
        crop,
        (
            max(1, round(crop_width * scale)),
            max(1, round(crop_height * scale))
        ),
        interpolation=cv2.INTER_AREA
    )

    # Transform the detection box into crop coordinates
    box = [
        round((x1 - cx1) * scale),
        round((y1 - cy1) * scale),
        round((x2 - cx1) * scale),
        round((y2 - cy1) * scale)
    ]

    # Run instance segmentation
    results = model.predict(
        source=preview,
        bboxes=[box],
        imgsz=1024,
        device="cpu",
        verbose=False
    )

    result = results[0]

    if result.masks is None or len(result.masks.data) == 0:
        print(f"No mask generated: {detection_id}")
        continue

    # Restore mask to the original crop resolution
    mask = result.masks.data[0].cpu().numpy()

    mask = cv2.resize(
        mask,
        (crop_width, crop_height),
        interpolation=cv2.INTER_NEAREST
    )

    mask = (mask > 0.5).astype(np.uint8) * 255

    # Save binary mask and transparent PNG
    mask_path = OUTPUT_DIR / f"{detection_id}_mask.png"
    cutout_path = OUTPUT_DIR / f"{detection_id}_cutout.png"

    cutout = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    cutout[:, :, 3] = mask

    cv2.imwrite(str(mask_path), mask)
    cv2.imwrite(str(cutout_path), cutout)

    # Create a preview on a light background
    alpha = mask.astype(np.float32) / 255.0

    composite = (
        crop.astype(np.float32) * alpha[:, :, None]
        + 235.0 * (1.0 - alpha[:, :, None])
    ).astype(np.uint8)

    # Create a contact sheet tile
    tile = np.full((330, 340, 3), 245, dtype=np.uint8)

    tile_scale = min(
        310 / crop_width,
        280 / crop_height
    )

    small = cv2.resize(
        composite,
        (
            max(1, round(crop_width * tile_scale)),
            max(1, round(crop_height * tile_scale))
        )
    )

    sh, sw = small.shape[:2]
    offset_x = (340 - sw) // 2
    offset_y = 35 + (285 - sh) // 2

    tile[offset_y:offset_y + sh, offset_x:offset_x + sw] = small

    cv2.putText(
        tile,
        f"{detection_id} ({confidence:.2f})",
        (8, 24),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.46,
        (20, 20, 20),
        1
    )

    tiles.append(tile)

    processed.append({
        "detection_id": detection_id,
        "confidence": confidence,
        "bbox_xyxy_original_px": [x1, y1, x2, y2],
        "crop_bbox_xyxy_original_px": [cx1, cy1, cx2, cy2],
        "mask_file": mask_path.name,
        "cutout_file": cutout_path.name,
        "segmentation_status": "generated_not_validated"
    })

# Save the contact sheet as a grid
if tiles:
    columns = 5
    rows = []

    for start in range(0, len(tiles), columns):
        row_tiles = tiles[start:start + columns]

        while len(row_tiles) < columns:
            row_tiles.append(
                np.full_like(tiles[0], 245)
            )

        rows.append(np.hstack(row_tiles))

    contact_sheet = np.vstack(rows)

    cv2.imwrite(
        str(OUTPUT_DIR / "contact_sheet.jpg"),
        contact_sheet
    )

# Save batch segmentation metadata
metadata = {
    "scan_id": SCAN_ID,
    "camera_id": camera_id,
    "detection_method": detection_method,
    "detection_source": DETECTIONS_PATH.name,
    "segmentation_model": "mobile_sam.pt",
    "processed_count": len(processed),
    "detections": processed
}

with open(
    OUTPUT_DIR / "batch_metadata.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(metadata, file, indent=4)

print("\nAFIS Multi-Camera Segmentation completed!")
print(f"Camera: {camera_id}")
print(f"Successfully processed: {len(processed)}")
print(f"Output directory: {OUTPUT_DIR}")
