
from pathlib import Path
import json
import cv2
import numpy as np
from ultralytics import SAM

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
PROCESSED_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID
OUTPUT_DIR = PROCESSED_DIR / "gige3_batch_top5"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

IMAGE_PATH = INPUT_DIR / "gige3_20261117_123006.jpg"
DETECTIONS_PATH = PROCESSED_DIR / "gige3_tiled_detections.json"

MAX_SHOES = 5
MAX_CROP_SIZE = 1024

# Load original camera image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

height, width = image.shape[:2]

# Load detected shoe bounding boxes
with open(DETECTIONS_PATH, "r", encoding="utf-8") as file:
    detection_data = json.load(file)

detections = sorted(
    detection_data["detections"],
    key=lambda item: item["confidence"],
    reverse=True
)[:MAX_SHOES]

print(f"Selected {len(detections)} shoe candidates")

# Load MobileSAM once
print("Loading MobileSAM...", flush=True)
model = SAM("mobile_sam.pt")

processed = []
tiles = []

for index, detection in enumerate(detections, start=1):
    detection_id = detection["detection_id"]
    confidence = detection["confidence"]

    x1, y1, x2, y2 = detection["bbox_xyxy_original_px"]

    print(f"\nProcessing {detection_id}", flush=True)

    # Add padding around the detected shoe
    pad_x = round((x2 - x1) * 0.30)
    pad_y = round((y2 - y1) * 0.30)

    crop_x1 = max(0, x1 - pad_x)
    crop_y1 = max(0, y1 - pad_y)
    crop_x2 = min(width, x2 + pad_x)
    crop_y2 = min(height, y2 + pad_y)

    crop = image[crop_y1:crop_y2, crop_x1:crop_x2]

    if crop.size == 0:
        print("Skipped: Empty crop")
        continue

    crop_h, crop_w = crop.shape[:2]

    # Resize crop for MobileSAM
    scale = min(
        MAX_CROP_SIZE / max(crop_w, crop_h),
        1.0
    )

    preview = cv2.resize(
        crop,
        (round(crop_w * scale), round(crop_h * scale)),
        interpolation=cv2.INTER_AREA
    )

    # Convert detection box into crop coordinates
    box = [
        round((x1 - crop_x1) * scale),
        round((y1 - crop_y1) * scale),
        round((x2 - crop_x1) * scale),
        round((y2 - crop_y1) * scale)
    ]

    # Run MobileSAM segmentation
    results = model.predict(
        source=preview,
        bboxes=[box],
        imgsz=1024,
        device="cpu",
        verbose=False
    )

    result = results[0]

    if result.masks is None or len(result.masks.data) == 0:
        print("Skipped: No segmentation mask")
        continue

    # Restore mask to original crop resolution
    mask = result.masks.data[0].cpu().numpy()

    mask = cv2.resize(
        mask,
        (crop_w, crop_h),
        interpolation=cv2.INTER_NEAREST
    )

    mask = (mask > 0.5).astype(np.uint8) * 255

    # Create transparent shoe image
    cutout = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    cutout[:, :, 3] = mask

    mask_path = OUTPUT_DIR / f"{detection_id}_mask.png"
    cutout_path = OUTPUT_DIR / f"{detection_id}_cutout.png"

    cv2.imwrite(str(mask_path), mask)
    cv2.imwrite(str(cutout_path), cutout)

    # Composite cutout onto a light background for inspection
    alpha = mask.astype(np.float32) / 255.0
    background = np.full_like(crop, 235)

    composite = (
        crop.astype(np.float32) * alpha[:, :, None]
        + background.astype(np.float32) * (1 - alpha[:, :, None])
    ).astype(np.uint8)

    # Create a fixed-size contact sheet tile
    tile = np.full((330, 340, 3), 245, dtype=np.uint8)

    tile_scale = min(310 / crop_w, 280 / crop_h)

    small = cv2.resize(
        composite,
        (
            max(1, round(crop_w * tile_scale)),
            max(1, round(crop_h * tile_scale))
        )
    )

    small_h, small_w = small.shape[:2]
    offset_x = (340 - small_w) // 2
    offset_y = 35 + (285 - small_h) // 2

    tile[
        offset_y:offset_y + small_h,
        offset_x:offset_x + small_w
    ] = small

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

    # Store segmentation metadata
    processed.append({
        "detection_id": detection_id,
        "confidence": confidence,
        "bbox_xyxy_original_px": [x1, y1, x2, y2],
        "mask_file": mask_path.name,
        "cutout_file": cutout_path.name,
        "segmentation_model": "mobile_sam.pt",
        "segmentation_status": "generated_not_validated"
    })

    print(f"Saved: {cutout_path.name}")


# Create a contact sheet with five columns
if tiles:
    columns = 5
    rows = []

    for start in range(0, len(tiles), columns):
        row_tiles = tiles[start:start + columns]

        # Fill incomplete rows with blank tiles
        while len(row_tiles) < columns:
            blank = np.full_like(tiles[0], 245)
            row_tiles.append(blank)

        rows.append(np.hstack(row_tiles))

    contact_sheet = np.vstack(rows)

    cv2.imwrite(
        str(OUTPUT_DIR / "contact_sheet.jpg"),
        contact_sheet
    )


# Save batch metadata
metadata = {
    "scan_id": SCAN_ID,
    "camera_id": "gige2",
    "processed_count": len(processed),
    "detections": processed
}

with open(OUTPUT_DIR / "batch_metadata.json", "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nBatch segmentation completed!")
print(f"Successfully processed: {len(processed)}/{len(detections)}")
print(f"Output directory: {OUTPUT_DIR}")
