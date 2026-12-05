
from pathlib import Path
from PIL import Image, ImageDraw
import json

# Project directories
BASE_DIR = Path(__file__).resolve().parent
SCAN_ID = "scan_20261117_123006"

DATA_DIR = (
    BASE_DIR / "data" / "processed" /
    "real_scans" / SCAN_ID
)

MATCHES_PATH = DATA_DIR / "shoe_matches.json"
OUTPUT_PATH = DATA_DIR / "shoe_001_multiview_comparison.jpg"

# Load matching metadata
with open(MATCHES_PATH, "r", encoding="utf-8") as file:
    matching_data = json.load(file)

matched_shoes = matching_data.get("matched_shoes", [])

shoe = next(
    (
        item for item in matched_shoes
        if item["shoe_id"] == "shoe_001"
    ),
    None
)

if shoe is None:
    raise ValueError("Shoe ID shoe_001 not found")

# Camera display order
CAMERAS = ["gige1", "gige2", "gige3"]

CAMERA_LABELS = {
    "gige1": "RIGHT CAMERA",
    "gige2": "TOP CAMERA",
    "gige3": "LEFT CAMERA"
}

# Contact sheet dimensions
PANEL_WIDTH = 450
PANEL_HEIGHT = 460
HEADER_HEIGHT = 100
BOTTOM_HEIGHT = 65

canvas_width = PANEL_WIDTH * len(CAMERAS)
canvas_height = HEADER_HEIGHT + PANEL_HEIGHT + BOTTOM_HEIGHT

canvas = Image.new(
    "RGB",
    (canvas_width, canvas_height),
    (245, 246, 248)
)

draw = ImageDraw.Draw(canvas)

print("Creating AFIS Multi-View Comparison...\n")

for index, camera_id in enumerate(CAMERAS):

    # Load the matching entry for each camera
    camera_data = shoe["views"].get(camera_id)

    if camera_data is None:
        raise ValueError(
            f"Missing matching data for {camera_id}"
        )

    detection_id = camera_data["detection_id"]

    cutout_path = DATA_DIR / camera_data["cutout_file"]

    if not cutout_path.exists():
        raise FileNotFoundError(
            f"Cutout not found: {cutout_path}"
        )

    # Load the transparent shoe image
    with Image.open(cutout_path) as source:
        image = source.convert("RGBA")

    # Crop transparent margins
    alpha = image.getchannel("A")
    bounding_box = alpha.getbbox()

    if bounding_box is None:
        raise RuntimeError(
            f"Empty segmentation: {detection_id}"
        )

    image = image.crop(bounding_box)

    # Resize while preserving aspect ratio
    image.thumbnail(
        (PANEL_WIDTH - 50, PANEL_HEIGHT - 50),
        Image.Resampling.LANCZOS
    )

    # Create a light background for each camera view
    panel = Image.new(
        "RGBA",
        (PANEL_WIDTH, PANEL_HEIGHT),
        (235, 238, 242, 255)
    )

    # Center the shoe inside the panel
    paste_x = (PANEL_WIDTH - image.width) // 2
    paste_y = (PANEL_HEIGHT - image.height) // 2

    panel.alpha_composite(
        image,
        (paste_x, paste_y)
    )

    # Insert the panel into the contact sheet
    panel_x = index * PANEL_WIDTH

    canvas.paste(
        panel.convert("RGB"),
        (panel_x, HEADER_HEIGHT)
    )

    # Draw camera and detection labels
    draw.text(
        (panel_x + 18, 18),
        CAMERA_LABELS[camera_id],
        fill=(20, 25, 35)
    )

    draw.text(
        (panel_x + 18, 45),
        detection_id,
        fill=(80, 90, 105)
    )

    print(f"Camera: {camera_id}")
    print(f"Detection: {detection_id}")
    print(f"Loaded: {cutout_path.name}\n")

# Add the shared shoe identifier
draw.text(
    (20, HEADER_HEIGHT + PANEL_HEIGHT + 20),
    "AFIS | Shoe ID: shoe_001 | Manual Multi-View Matching",
    fill=(30, 40, 55)
)

# Save the comparison image
canvas.save(
    OUTPUT_PATH,
    quality=95
)

print("Multi-View Comparison completed!")
print(f"Saved: {OUTPUT_PATH}")
