
from pathlib import Path
import cv2
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent
SCAN_ID = "scan_20261117_123006"
TIMESTAMP = "20261117_123006"

INPUT_DIR = BASE_DIR / "data" / "real_scans" / SCAN_ID
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "real_scans" / SCAN_ID

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CAMERAS = ["cam0", "cam1", "gige1", "gige2", "gige3"]

scan_metadata = {
    "scan_id": SCAN_ID,
    "camera_count": len(CAMERAS),
    "calibration_status": "not_calibrated",
    "cameras": {}
}

print("Starting AFIS Real Camera Preprocessing...\n")

for camera in CAMERAS:
    image_path = INPUT_DIR / f"{camera}_{TIMESTAMP}.jpg"
    json_path = INPUT_DIR / f"{camera}_{TIMESTAMP}.json"

    if not image_path.exists():
        raise FileNotFoundError(f"Missing image: {image_path}")

    if not json_path.exists():
        raise FileNotFoundError(f"Missing metadata: {json_path}")

    # Load camera metadata
    with open(json_path, "r", encoding="utf-8") as file:
        camera_data = json.load(file)

    if camera_data.get("camera") != camera:
        raise ValueError(f"Camera ID mismatch: {camera}")

    # Load camera image
    image = cv2.imread(str(image_path))

    if image is None:
        raise RuntimeError(f"Cannot read image: {image_path}")

    height, width = image.shape[:2]

    # Read camera capture information
    original_width = camera_data["width"]
    original_height = camera_data["height"]

    is_preview = (
        width != original_width or
        height != original_height
    )

    capture_info = camera_data.get("snapshot_all", {})
    settings = camera_data.get("settings", {})
    features = camera_data.get("features", {})

    # Store validated scan metadata
    scan_metadata["cameras"][camera] = {
        "image_file": image_path.name,
        "metadata_file": json_path.name,
        "image_resolution_px": [width, height],
        "capture_resolution_px": [
            original_width,
            original_height
        ],
        "is_resized_image": is_preview,
        "camera_model": camera_data.get("model"),
        "camera_serial": camera_data.get("serial"),
        "lens_type": settings.get("lens"),
        "capture_timestamp": camera_data.get("taken_at"),
        "capture_offset_ms": capture_info.get("offset_ms"),
        "trigger_source": features.get("TriggerSource"),
        "distortion_corrected": False,
        "segmentation_completed": False
    }

    print(f"Camera: {camera}")
    print(f"  Image: {width} x {height}")
    print(
        f"  Capture resolution: "
        f"{original_width} x {original_height}"
    )
    print(f"  Resized image: {is_preview}")
    print(f"  Capture offset: {capture_info.get('offset_ms')} ms")
    print("  Status: OK\n")

# Save consolidated metadata
output_path = OUTPUT_DIR / "scan_metadata.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(scan_metadata, file, indent=4)

print("AFIS Real Camera Preprocessing completed!")
print(f"Cameras validated: {len(scan_metadata['cameras'])}/5")
print(f"Metadata saved: {output_path}")
