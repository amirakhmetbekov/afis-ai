
from pathlib import Path
import cv2
import json
import math

# Project paths
BASE_DIR = Path(__file__).resolve().parent

IMAGE_PATH = (
    BASE_DIR / "data" / "multiview" /
    "shoe_001" / "top_measurement.jpg"
)

OUTPUT_DIR = (
    BASE_DIR / "data" / "processed" /
    "multiview" / "shoe_001"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Known distance between ruler markings
REFERENCE_DISTANCE_CM = 20.0

# Load measurement image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

h, w = image.shape[:2]

print(f"Image size: {w} x {h}")

# Crop the ruler region for easier point selection
x1 = int(w * 0.62)
y1 = int(h * 0.26)
x2 = int(w * 0.76)
y2 = int(h * 0.80)

ruler_crop = image[y1:y2, x1:x2]

# Enlarge the ruler preview
preview_scale = 1.25

preview = cv2.resize(
    ruler_crop,
    None,
    fx=preview_scale,
    fy=preview_scale
)

points = []


def on_click(event, x, y, flags, param):
    if event != cv2.EVENT_LBUTTONDOWN:
        return

    if len(points) >= 2:
        return

    # Convert preview coordinates to original image coordinates
    original_x = round(x / preview_scale) + x1
    original_y = round(y / preview_scale) + y1

    points.append([original_x, original_y])

    # Draw the selected point
    cv2.circle(
        preview,
        (x, y),
        5,
        (0, 0, 255),
        -1
    )

    cv2.imshow("Ruler Calibration", preview)

    print(f"Point {len(points)}: {points[-1]}")


print("\nSelect two ruler markings:")
print("1. Click the 10 cm mark")
print("2. Click the 30 cm mark")
print("3. Press any key to finish")

cv2.imshow("Ruler Calibration", preview)
cv2.setMouseCallback("Ruler Calibration", on_click)

cv2.waitKey(0)
cv2.destroyAllWindows()

if len(points) != 2:
    raise RuntimeError("Two calibration points are required")

# Calculate the pixel distance
pixel_distance = math.dist(points[0], points[1])

pixels_per_cm = pixel_distance / REFERENCE_DISTANCE_CM
cm_per_pixel = REFERENCE_DISTANCE_CM / pixel_distance

# Save scale calibration metadata
metadata = {
    "shoe_id": "shoe_001",
    "image": IMAGE_PATH.name,
    "reference_type": "ruler",
    "reference_marks_cm": [10, 30],
    "reference_distance_cm": REFERENCE_DISTANCE_CM,
    "reference_points_px": points,
    "reference_distance_px": round(pixel_distance, 2),
    "pixels_per_cm": round(pixels_per_cm, 4),
    "cm_per_pixel": round(cm_per_pixel, 6),
    "calibration_method": "manual_ruler_points",
    "measurement_plane": "table_surface"
}

output_path = OUTPUT_DIR / "measurement_scale.json"

with open(output_path, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\n=== SCALE CALIBRATION RESULTS ===")
print(f"Reference distance: {REFERENCE_DISTANCE_CM} cm")
print(f"Pixel distance: {pixel_distance:.2f} px")
print(f"Pixels per cm: {pixels_per_cm:.4f}")
print(f"Centimeters per pixel: {cm_per_pixel:.6f}")
print(f"\nSaved: {output_path}")
