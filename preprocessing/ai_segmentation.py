
from pathlib import Path
from PIL import Image
from rembg import remove, new_session

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

INPUT = BASE_DIR / "data" / "raw" / "shoe_02.jpg"
PROCESSED = BASE_DIR / "data" / "processed"
RESULTS = BASE_DIR / "results"

PROCESSED.mkdir(parents=True, exist_ok=True)
RESULTS.mkdir(parents=True, exist_ok=True)

# Load original image
original = Image.open(INPUT).convert("RGB")

# Load pretrained AI segmentation model
print("Loading AI model...")
session = new_session("u2net")

# Remove background
print("Processing shoe image...")
segmented = remove(original, session=session).convert("RGBA")

# Save transparent image
segmented.save(PROCESSED / "shoe_02_ai_transparent.png")

# Create image with white background
white_background = Image.new("RGBA", segmented.size, "white")
white_background.alpha_composite(segmented)
ai_result = white_background.convert("RGB")

ai_result.save(PROCESSED / "shoe_02_ai_processed.png")

# Load previous GrabCut result
grabcut = Image.open(
    PROCESSED / "shoe_02_processed.png"
).convert("RGB")

# Create comparison: Original | GrabCut | AI
width, height = original.size
comparison = Image.new("RGB", (width * 3, height), "white")

comparison.paste(original, (0, 0))
comparison.paste(grabcut.resize((width, height)), (width, 0))
comparison.paste(ai_result, (width * 2, 0))

comparison.save(RESULTS / "segmentation_comparison_02.png")

print("AI segmentation completed successfully!")
print("Comparison saved to results/segmentation_comparison_02.png")
