
from pathlib import Path
import cv2
import numpy as np

BASE_DIR = Path(__file__).resolve().parents[2]
IMAGE_DIR = BASE_DIR / "data" / "calibration"
OUTPUT = BASE_DIR / "results" / "camera_calibration.npz"

pattern_size = (9, 6)

# 3D coordinates of chessboard corners
objp = np.zeros((9 * 6, 3), np.float32)
objp[:, :2] = np.mgrid[0:9, 0:6].T.reshape(-1, 2)

object_points = []
image_points = []

criteria = (
    cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER,
    30,
    0.001
)

image_size = None

for path in sorted(IMAGE_DIR.glob("left*.jpg")):
    image = cv2.imread(str(path))

    if image is None:
        continue

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    current_size = gray.shape[::-1]

    if image_size is not None and current_size != image_size:
        print(f"Skipped {path.name}: different image size")
        continue

    found, corners = cv2.findChessboardCorners(
        gray, pattern_size, None
    )

    if found:
        corners = cv2.cornerSubPix(
            gray, corners, (11, 11), (-1, -1), criteria
        )

        object_points.append(objp.copy())
        image_points.append(corners)
        image_size = current_size

        print(f"{path.name}: corners detected")
    else:
        print(f"{path.name}: corners not found")

if len(object_points) < 3:
    raise RuntimeError("Not enough calibration images.")

rms, camera_matrix, dist_coeffs, rvecs, tvecs = (
    cv2.calibrateCamera(
        object_points,
        image_points,
        image_size,
        None,
        None
    )
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

np.savez(
    OUTPUT,
    camera_matrix=camera_matrix,
    dist_coeffs=dist_coeffs,
    image_size=np.array(image_size)
)

print("\n=== CALIBRATION RESULTS ===")
print("Images used:", len(object_points))
print("\nCamera Matrix:")
print(camera_matrix)
print("\nDistortion Coefficients:")
print(dist_coeffs)
print("\nRMS Reprojection Error:", rms)
print("\nSaved:", OUTPUT)
