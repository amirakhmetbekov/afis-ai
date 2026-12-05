
from pathlib import Path
import argparse
import cv2
from rembg import remove

from preprocessing.calibration.camera_utils import undistort_image

parser = argparse.ArgumentParser(description="AFIS Preprocessing Pipeline")
parser.add_argument("--input", required=True)
parser.add_argument("--output", required=True)
parser.add_argument("--calibration", default=None)

args = parser.parse_args()

# Step 1: Load camera image
image = cv2.imread(args.input)

if image is None:
    raise FileNotFoundError(f"Image not found: {args.input}")

print("Step 1: Image loaded")

# Step 2: Correct lens distortion (when calibration is available)
if args.calibration:
    image = undistort_image(image, args.calibration)
    print("Step 2: Lens distortion corrected")
else:
    print("Step 2: Skipped (no camera calibration supplied)")

# Step 3: AI background removal
success, encoded_image = cv2.imencode(".png", image)

if not success:
    raise RuntimeError("Failed to encode image")

print("Step 3: Running U2-Net segmentation...")

cutout = remove(encoded_image.tobytes())

# Step 4: Save transparent PNG
output_path = Path(args.output)
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_bytes(cutout)

print("Step 4: Processed image saved")
print("Output:", output_path)
