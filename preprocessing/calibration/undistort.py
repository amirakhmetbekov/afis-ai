
from pathlib import Path
import argparse
import cv2
import numpy as np

parser = argparse.ArgumentParser()

parser.add_argument("--input", required=True)
parser.add_argument("--calibration", required=True)
parser.add_argument("--output", required=True)

args = parser.parse_args()

# Load camera calibration
with np.load(args.calibration) as calibration:
    camera_matrix = calibration["camera_matrix"]
    dist_coeffs = calibration["dist_coeffs"]
    calibration_size = tuple(calibration["image_size"])

# Load image
image = cv2.imread(args.input)

if image is None:
    raise FileNotFoundError(f"Image not found: {args.input}")
image_size = (image.shape[1], image.shape[0])

if image_size != calibration_size:
    raise ValueError(
        f"Image resolution {image_size} does not match "
        f"calibration resolution {calibration_size}"
    )

print("Resolution check passed:", image_size)

# Correct lens distortion
corrected = cv2.undistort(
    image,
    camera_matrix,
    dist_coeffs,
    None,
    camera_matrix
)

# Save corrected image
output_path = Path(args.output)
output_path.parent.mkdir(parents=True, exist_ok=True)

cv2.imwrite(str(output_path), corrected)

print("Undistortion completed!")
print("Input:", args.input)
print("Output:", output_path)
