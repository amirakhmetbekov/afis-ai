
from pathlib import Path
from PIL import Image, ImageOps
from rembg import remove

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = (
    BASE_DIR / "data" / "multiview" /
    "shoe_001" / "bottom_measurement.jpg"
)

OUTPUT = (
    BASE_DIR / "data" / "processed" /
    "multiview" / "shoe_001"
)

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load the measurement photograph
with Image.open(INPUT) as source:
    image = ImageOps.exif_transpose(source).convert("RGB")

w, h = image.size

print(f"Original image: {w} x {h}")

# Select the outsole region while excluding most of the ruler
roi = (
    int(w * 0.25),
    int(h * 0.18),
    int(w * 0.66),
    int(h * 0.83)
)

shoe_region = image.crop(roi)

# Save the selected region for inspection
shoe_region.save(OUTPUT / "bottom_measurement_roi.jpg")

# Run AI background removal
print("Segmenting outsole...", flush=True)

cutout = remove(shoe_region).convert("RGBA")

# Extract the segmentation mask
alpha = cutout.getchannel("A")

mask = alpha.point(
    lambda value: 255 if value >= 128 else 0
)

# Save the transparent cutout and mask
cutout.save(OUTPUT / "bottom_measurement_cutout.png")
mask.save(OUTPUT / "bottom_measurement_mask.png")

print("Outsole segmentation completed!")
print("Saved: bottom_measurement_roi.jpg")
print("Saved: bottom_measurement_cutout.png")
print("Saved: bottom_measurement_mask.png")
