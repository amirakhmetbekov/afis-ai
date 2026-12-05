from pathlib import Path
import cv2
import numpy as np
from ultralytics import SAM

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "raw" / "shoe_02.jpg"
OUTPUT = BASE_DIR / "results"
OUTPUT.mkdir(parents=True, exist_ok=True)

image = cv2.imread(str(INPUT))
if image is None:
    raise FileNotFoundError(f"Image not found: {INPUT}")

h, w = image.shape[:2]
print("Image size:", w, "x", h)

print("Loading MobileSAM...", flush=True)
model = SAM("mobile_sam.pt")

# Manual crop regions for each shoe: [x1, y1, x2, y2]
shoe_regions = [
    [250, 3300, 1900, 5200],   # back shoe
    [1300, 3300, 3600, 5300]   # front shoe
]

overlay = image.copy()
colors = [
    (255, 100, 0),   # blue-ish in BGR
    (0, 140, 255)    # orange in BGR
]

for i, (x1, y1, x2, y2) in enumerate(shoe_regions):
    crop = image[y1:y2, x1:x2].copy()

    # prompt point near crop center
    crop_h, crop_w = crop.shape[:2]
    point = [[crop_w // 2, crop_h // 2]]

    print(f"Segmenting shoe {i+1}...", flush=True)

    results = model.predict(
        source=crop,
        points=point,
        labels=[1],
        imgsz=640,
        device="cpu",
        verbose=False
    )

    result = results[0]

    if result.masks is None or len(result.masks.data) == 0:
        print(f"No mask found for shoe {i+1}")
        continue

    # take first mask
    mask = result.masks.data[0].cpu().numpy()
    mask = cv2.resize(
        mask,
        (crop_w, crop_h),
        interpolation=cv2.INTER_NEAREST
    )
    mask = (mask > 0.5).astype(np.uint8)

    # save raw mask
    cv2.imwrite(str(OUTPUT / f"shoe_{i+1}_mask_refined.png"), mask * 255)

    # transparent cutout
    rgba = cv2.cvtColor(crop, cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = mask * 255
    cv2.imwrite(str(OUTPUT / f"shoe_{i+1}_cutout.png"), rgba)

    # place mask back on full image for visualization
    full_mask = np.zeros((h, w), dtype=np.uint8)
    full_mask[y1:y2, x1:x2] = mask

    color = colors[i % len(colors)]
    overlay[full_mask == 1] = (
        0.6 * overlay[full_mask == 1] + 0.4 * np.array(color)
    ).astype(np.uint8)

    contours, _ = cv2.findContours(
        full_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )
    cv2.drawContours(overlay, contours, -1, color, 4)

    # draw crop rectangle
    cv2.rectangle(overlay, (x1, y1), (x2, y2), color, 3)

cv2.imwrite(str(OUTPUT / "instance_segmentation_refined.png"), overlay)

print("Refined instance segmentation completed!")
print("Saved:")
print("- shoe_1_mask_refined.png")
print("- shoe_2_mask_refined.png")
print("- shoe_1_cutout.png")
print("- shoe_2_cutout.png")
print("- instance_segmentation_refined.png")