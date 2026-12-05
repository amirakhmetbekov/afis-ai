
from pathlib import Path
import cv2

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed" / "multiview" / "shoe_001"

input_path = DATA_DIR / "bottom_cleaned.png"
output_path = DATA_DIR / "bottom_cleaned_final.png"

image = cv2.imread(str(input_path), cv2.IMREAD_UNCHANGED)

if image is None or image.shape[2] != 4:
    raise ValueError("Expected a transparent PNG image")

# Resize the preview while preserving original coordinates
h, w = image.shape[:2]
scale = min(900 / max(w, h), 1.0)

preview = cv2.resize(
    image[:, :, :3],
    (round(w * scale), round(h * scale))
)

print("Select a rectangle containing ONLY the remaining tape.")
print("Press ENTER to confirm the selection.")

# Select the unwanted area
x, y, rw, rh = cv2.selectROI(
    "Remove Tape",
    preview,
    showCrosshair=True
)

cv2.destroyAllWindows()

if rw == 0 or rh == 0:
    raise RuntimeError("No region selected")

# Convert selection to original image coordinates
x1 = round(x / scale)
y1 = round(y / scale)
x2 = round((x + rw) / scale)
y2 = round((y + rh) / scale)

# Make the selected region transparent
image[y1:y2, x1:x2, 3] = 0

cv2.imwrite(str(output_path), image)

print("Saved:", output_path)
