
from pathlib import Path
import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[2]

IMAGE_PATH = BASE_DIR / "data" / "calibration" / "left01.jpg"
CALIBRATION_PATH = BASE_DIR / "results" / "camera_calibration.npz"
OUTPUT_PATH = BASE_DIR / "results" / "undistortion_comparison.jpg"

# Load calibration parameters
calibration = np.load(CALIBRATION_PATH)

camera_matrix = calibration["camera_matrix"]
dist_coeffs = calibration["dist_coeffs"]

# Load original image
image = cv2.imread(str(IMAGE_PATH))

if image is None:
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

h, w = image.shape[:2]

# Calculate optimized camera matrix
new_camera_matrix, roi = cv2.getOptimalNewCameraMatrix(
    camera_matrix,
    dist_coeffs,
    (w, h),
    1,
    (w, h)
)

# Correct lens distortion
corrected = cv2.undistort(
    image,
    camera_matrix,
    dist_coeffs,
    None,
    new_camera_matrix
)

# Create before / after comparison
before = image.copy()
after = corrected.copy()

cv2.putText(
    before, "BEFORE",
    (20, 35),
    cv2.FONT_HERSHEY_SIMPLEX,
    1, (0, 255, 0), 2
)

cv2.putText(
    after, "AFTER",
    (20, 35),
    cv2.FONT_HERSHEY_SIMPLEX,
    1, (0, 255, 0), 2
)

comparison = np.hstack((before, after))

# Save corrected image for further preprocessing
processed_dir = BASE_DIR / "data" / "processed"
processed_dir.mkdir(parents=True, exist_ok=True)

cv2.imwrite(
    str(processed_dir / "left01_undistorted.jpg"),
    corrected
)
cv2.imwrite(str(OUTPUT_PATH), comparison)

print("Lens distortion correction completed!")
print("Saved:", OUTPUT_PATH)
