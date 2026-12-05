
from pathlib import Path
from PIL import Image, ImageOps
from rembg import remove
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent
INPUT_DIR = BASE_DIR / "data" / "multiview" / "shoe_001"
OUTPUT_DIR = BASE_DIR / "data" / "processed" / "multiview" / "shoe_001"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Expected camera views
VIEWS = [
    "top",
    "left",
    "right",
    "front_angle",
    "bottom"
]

# Maximum image dimension for faster processing
MAX_DIMENSION = 1600

metadata = {
    "shoe_id": "shoe_001",
    "processing_method": "rembg",
    "measurement_unit": "pixels",
    "physical_size_mm": None,
    "views": {}
}

print("Starting AFIS Multi-View Preprocessing...\n")

for view in VIEWS:

    # Find the image using supported extensions
    image_path = None

    for extension in [".jpg", ".jpeg", ".png", ".JPG", ".JPEG"]:
        candidate = INPUT_DIR / f"{view}{extension}"

        if candidate.exists():
            image_path = candidate
            break

    if image_path is None:
        print(f"WARNING: Image not found for {view}")
        continue

    print(f"Processing: {view}", flush=True)

    # Load image and correct EXIF orientation
    with Image.open(image_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")

    original_width, original_height = image.size

    # Resize for faster AI inference
    image.thumbnail(
        (MAX_DIMENSION, MAX_DIMENSION),
        Image.Resampling.LANCZOS
    )

    processed_width, processed_height = image.size

    # Remove the background
    result = remove(image).convert("RGBA")

    # Extract the alpha channel as a mask
    alpha = result.getchannel("A")

    # Create a binary mask for measurement
    binary_mask = alpha.point(
        lambda value: 255 if value >= 128 else 0
    )

    bbox = binary_mask.getbbox()

    # Save the segmentation mask
    mask_path = OUTPUT_DIR / f"{view}_mask.png"
    binary_mask.save(mask_path)

    # Save the transparent image
    cutout_path = OUTPUT_DIR / f"{view}_cutout.png"
    result.save(cutout_path)

    # Calculate foreground bounding box dimensions
    if bbox is not None:
        x1, y1, x2, y2 = bbox

        bbox_width = x2 - x1
        bbox_height = y2 - y1

        bounding_box = [x1, y1, x2, y2]

    else:
        bbox_width = 0
        bbox_height = 0
        bounding_box = None

    # Save metadata for this view
    metadata["views"][view] = {
        "source_file": image_path.name,
        "original_resolution_px": [
            original_width,
            original_height
        ],
        "processed_resolution_px": [
            processed_width,
            processed_height
        ],
        "foreground_bbox_px": bounding_box,
        "foreground_width_px": bbox_width,
        "foreground_height_px": bbox_height,
        "mask_file": mask_path.name,
        "cutout_file": cutout_path.name,
        "distortion_corrected": False,
        "physical_measurement_status": "not_calibrated"
    }

    print(f"  Original: {original_width} x {original_height}")
    print(f"  Processed: {processed_width} x {processed_height}")
    print(f"  Foreground size: {bbox_width} x {bbox_height} px")
    print(f"  Saved: {cutout_path.name}\n")

# Save metadata as JSON
metadata_path = OUTPUT_DIR / "metadata.json"

with open(metadata_path, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("AFIS Multi-View Preprocessing completed!")
print(f"Processed views: {len(metadata['views'])}/5")
print(f"Output directory: {OUTPUT_DIR}")
print(f"Metadata saved: {metadata_path}")
