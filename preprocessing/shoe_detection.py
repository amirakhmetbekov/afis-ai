
from pathlib import Path
import cv2
from ultralytics import YOLOWorld

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
INPUT = BASE_DIR / "data" / "raw" / "shoe_02.jpg"
OUTPUT = BASE_DIR / "results"

OUTPUT.mkdir(parents=True, exist_ok=True)

# Load pretrained YOLO-World model
print("Loading YOLO-World model...")
model = YOLOWorld("yolov8s-world.pt")

# Detect shoes only
model.set_classes(["sneaker"])

print("Detecting shoes...")
results = model.predict(
    source=str(INPUT),
    conf=0.15,
    imgsz=640,
    device="cpu"
)

# Save image with bounding boxes
result = results[0]
annotated = result.plot()

cv2.imwrite(
    str(OUTPUT / "shoe_detection_02.png"),
    annotated
)

print(f"Shoes detected: {len(result.boxes)}")
print("Detection completed!")
