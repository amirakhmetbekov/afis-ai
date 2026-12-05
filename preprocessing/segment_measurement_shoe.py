
from pathlib import Path
from PIL import Image, ImageOps
from rembg import remove
import json

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "multiview" / "shoe_001" / "top_measurement.jpg"
OUTPUT = BASE_DIR / "data" / "processed" / "multiview" / "shoe_001"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load the measurement image
with Image.open(INPUT) as source:
    image = ImageOps.exif_transpose(source).convert("RGB")

w, h = image.size

# Select the shoe region while excluding the ruler
roi = (
    int(w * 0.25),
    int(h * 0.18),
    int(w * 0.58),
    int(h * 0.88)
)

shoe_region = image.crop(roi)

# Run background removal
print("Segmenting shoe...", flush=True)
cutout = remove(shoe_region).convert("RGBA")

# Extract the binary segmentation mask
alpha = cutout.getchannel("A")
mask = alpha.point(lambda value: 255 if value >= 128 else 0)

# Save outputs
cutout.save(OUTPUT / "measurement_shoe_cutout.png")
mask.save(OUTPUT / "measurement_shoe_mask.png")

with open(OUTPUT / "measurement_roi.json", "w") as file:
    json.dump({"roi": roi}, file, indent=4)

print("Measurement shoe segmentation completed!")
print("Saved: measurement_shoe_cutout.png")
print("Saved: measurement_shoe_mask.png")
