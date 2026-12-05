
from pathlib import Path
import cv2

BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_PATH = BASE_DIR / "data" / "calibration" / "left01.jpg"
OUTPUT_PATH = BASE_DIR / "results" / "calibration_corners.jpg"

image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Number of INTERNAL corners: columns, rows
pattern_size = (9, 6)

found, corners = cv2.findChessboardCorners(
    gray,
    pattern_size,
    None
)

print("Chessboard detected:", found)

if found:
    cv2.drawChessboardCorners(
        image,
        pattern_size,
        corners,
        found
    )

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
cv2.imwrite(str(OUTPUT_PATH), image)

print("Saved:", OUTPUT_PATH)
