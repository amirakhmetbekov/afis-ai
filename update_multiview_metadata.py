
from pathlib import Path
from PIL import Image
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data" / "processed" / "multiview" / "shoe_001"

# Load existing metadata
metadata_path = DATA_DIR / "metadata.json"

with open(metadata_path, "r", encoding="utf-8") as file:
    metadata = json.load(file)

# Use the cleaned images when available
view_files = {
    "top": "top_cleaned.png",
    "left": "left_cutout.png",
    "right": "right_cutout.png",
    "front_angle": "front_angle_cutout.png",
    "bottom": "bottom_cleaned_final.png"
}

print("Updating AFIS Multi-View Metadata...\n")

for view, filename in view_files.items():

    image_path = DATA_DIR / filename

    if not image_path.exists():
        raise FileNotFoundError(image_path)

    # Load the final transparent image
    image = Image.open(image_path).convert("RGBA")

    # Extract the alpha channel
    alpha = image.getchannel("A")

    # Create a binary mask
    mask = alpha.point(
        lambda value: 255 if value >= 128 else 0
    )

    # Calculate the final bounding box
    bbox = mask.getbbox()

    if bbox is None:
        print(f"WARNING: No foreground detected in {view}")
        continue

    x1, y1, x2, y2 = bbox

    width_px = x2 - x1
    height_px = y2 - y1

    # Save updated measurements separately
    metadata["views"][view]["final_cutout_file"] = filename
    metadata["views"][view]["final_bbox_px"] = [
        x1, y1, x2, y2
    ]
    metadata["views"][view]["final_width_px"] = width_px
    metadata["views"][view]["final_height_px"] = height_px

    metadata["views"][view]["manual_cleanup"] = (
        view == "bottom"
    )

    print(f"{view}: {width_px} x {height_px} px")

# Keep physical measurements unavailable until calibration
metadata["physical_size_mm"] = None
metadata["measurement_unit"] = "pixels"
metadata["physical_measurement_status"] = "not_calibrated"

# Save without overwriting the original metadata
output_path = DATA_DIR / "metadata_final.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nMetadata updated successfully!")
print("Saved:", output_path)
