
from pathlib import Path
import cv2
import numpy as np
from ultralytics import SAM

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "processed" / "shoe_02_final.png"
OUTPUT = BASE_DIR / "results"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load the processed image with transparency
image = cv2.imread(str(INPUT), cv2.IMREAD_UNCHANGED)

if image is None:
    raise FileNotFoundError(f"Image not found: {INPUT}")

# Composite the transparent image onto a black background
if image.ndim == 3 and image.shape[2] == 4:
    alpha = image[:, :, 3:4] / 255.0
    image = (image[:, :, :3] * alpha).astype(np.uint8)

# Resize the image for faster inference
h, w = image.shape[:2]
scale = min(1200 / max(w, h), 1.0)

small = cv2.resize(
    image,
    (round(w * scale), round(h * scale)),
    interpolation=cv2.INTER_AREA
)

print(f"Original image: {w} x {h}")
print(f"Resized image: {small.shape[1]} x {small.shape[0]}")

# Bounding boxes selected for each shoe
shoe_boxes = [
    [263, 3002, 3134, 4451],   # Back shoe
    [1005, 3536, 3883, 4978]   # Front shoe
]

# Positive points selected inside each shoe
shoe_points = [
    [943, 3959],    # Back shoe
    [2309, 4382]    # Front shoe
]

# Load the MobileSAM model
print("Loading MobileSAM...", flush=True)
model = SAM("mobile_sam.pt")

# Prepare the visualization
overlay = small.copy()

colors = [
    (255, 100, 0),  # Blue for the back shoe
    (0, 140, 255)   # Orange for the front shoe
]

for i in range(len(shoe_boxes)):

    # Scale the bounding box
    box = [
        round(value * scale)
        for value in shoe_boxes[i]
    ]

    # Scale the positive point
    point = [
        round(value * scale)
        for value in shoe_points[i]
    ]

    # Prepare positive point prompts
    prompt_points = [point]
    prompt_labels = [1]

    # Exclude the front shoe when segmenting the back shoe
    if i == 0:
        negative_point = [
            round(value * scale)
            for value in shoe_points[1]
        ]

        prompt_points.append(negative_point)
        prompt_labels.append(0)

    print(f"\nSegmenting shoe {i + 1}...", flush=True)
    print(f"Bounding box: {box}")
    print(f"Prompt points: {prompt_points}")
    print(f"Prompt labels: {prompt_labels}")

    # Run MobileSAM using box and point prompts
    results = model.predict(
        source=small,
        bboxes=[box],
        points=[prompt_points],
        labels=[prompt_labels],
        imgsz=1024,
        device="cpu",
        verbose=False
    )

    result = results[0]

    if result.masks is None or len(result.masks.data) == 0:
        print(f"No mask found for shoe {i + 1}")
        continue

    # Extract the predicted segmentation mask
    mask = result.masks.data[0].cpu().numpy()

    # Match the mask to the resized image dimensions
    mask = cv2.resize(
        mask,
        (small.shape[1], small.shape[0]),
        interpolation=cv2.INTER_NEAREST
    )

    # Convert the mask to binary
    mask = (mask > 0.5).astype(np.uint8)

    # Save the segmentation mask
    mask_path = OUTPUT / f"shoe_{i + 1}_box_mask.png"

    cv2.imwrite(
        str(mask_path),
        mask * 255
    )

    # Add the colored segmentation overlay
    color = np.array(colors[i], dtype=np.float32)

    overlay[mask == 1] = (
        0.6 * overlay[mask == 1]
        + 0.4 * color
    ).astype(np.uint8)

    # Draw the bounding box
    x1, y1, x2, y2 = box

    cv2.rectangle(
        overlay,
        (x1, y1),
        (x2, y2),
        colors[i],
        2
    )

    # Draw the positive point
    cv2.circle(
        overlay,
        tuple(point),
        6,
        (0, 0, 255),
        -1
    )

    # Draw negative points in green
    if i == 0:
        cv2.circle(
            overlay,
            tuple(negative_point),
            6,
            (0, 255, 0),
            -1
        )

    print(f"Mask saved: {mask_path}")

# Save the final visualization
preview_path = OUTPUT / "shoes_box_segmentation.png"

cv2.imwrite(
    str(preview_path),
    overlay
)

print("\nInstance segmentation completed!")
print(f"Preview saved: {preview_path}")
