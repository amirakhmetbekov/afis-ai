
from pathlib import Path
import json

import torch
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

# Project directories
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"

DATA_DIR = (
    BASE_DIR / "data" / "processed" /
    "real_scans" / SCAN_ID
)

IMAGE_PATH = DATA_DIR / "shoe_001_brand_logo.png"
OUTPUT_PATH = DATA_DIR / "shoe_001_logo_predictions.json"

MODEL_NAME = "openai/clip-vit-base-patch32"

BRANDS = [
    "Nike",
    "Adidas",
    "New Balance",
    "ASICS",
    "Puma",
    "HOKA",
    "Brooks",
    "Saucony",
    "Skechers",
    "Reebok",
    "Under Armour",
    "Converse",
    "Vans"
]

# Load the cropped logo image
with Image.open(IMAGE_PATH) as source:
    image = source.convert("RGB")

print(f"Logo resolution: {image.width} x {image.height}")

# Prepare logo-specific text descriptions
prompts = [
    f"A close-up photograph of the {brand} brand logo on a sneaker."
    for brand in BRANDS
]

# Load the pretrained CLIP model
print("Loading CLIP...", flush=True)

processor = CLIPProcessor.from_pretrained(MODEL_NAME)
model = CLIPModel.from_pretrained(MODEL_NAME)
model.eval()

# Prepare model inputs
inputs = processor(
    text=prompts,
    images=image,
    return_tensors="pt",
    padding=True
)

# Run zero-shot logo classification
print("Analyzing shoe logo...", flush=True)

with torch.inference_mode():
    outputs = model(**inputs)
    scores = outputs.logits_per_image.softmax(dim=1)[0]

# Rank brand candidates
predictions = sorted(
    [
        {
            "brand": brand,
            "relative_score": round(float(score), 4)
        }
        for brand, score in zip(BRANDS, scores)
    ],
    key=lambda item: item["relative_score"],
    reverse=True
)

print("\n=== AFIS LOGO RECOGNITION ===")

for index, prediction in enumerate(predictions[:5], start=1):
    print(
        f"{index}. {prediction['brand']}: "
        f"{prediction['relative_score']:.4f}"
    )

# Save model predictions for evaluation
metadata = {
    "shoe_id": "shoe_001",
    "image_file": IMAGE_PATH.name,
    "model": MODEL_NAME,
    "method": "zero_shot_logo_clip",
    "predicted_brand": predictions[0]["brand"],
    "score_type": "relative_candidate_similarity",
    "top_predictions": predictions[:5],
    "validation_status": "pending_manual_review"
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nLogo recognition completed!")
print(f"Saved: {OUTPUT_PATH}")
