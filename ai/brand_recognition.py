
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

IMAGE_PATH = (
    DATA_DIR / "gige1_standard_top5" /
    "gige1_shoe_004_cutout.png"
)

OUTPUT_PATH = DATA_DIR / "shoe_001_brand_predictions.json"

# Candidate shoe brands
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

MODEL_NAME = "openai/clip-vit-base-patch32"

# Load the transparent shoe image
if not IMAGE_PATH.exists():
    raise FileNotFoundError(f"Image not found: {IMAGE_PATH}")

with Image.open(IMAGE_PATH) as source:
    image = source.convert("RGBA")

# Composite the shoe onto a white background
background = Image.new("RGBA", image.size, (255, 255, 255, 255))
image = Image.alpha_composite(background, image).convert("RGB")

# Prepare text descriptions for zero-shot classification
prompts = [
    f"A product photo of a {brand} athletic shoe."
    for brand in BRANDS
]

# Load the pretrained CLIP model
print("Loading CLIP model...", flush=True)

processor = CLIPProcessor.from_pretrained(MODEL_NAME)
model = CLIPModel.from_pretrained(MODEL_NAME)

model.eval()

# Prepare image and text inputs
inputs = processor(
    text=prompts,
    images=image,
    return_tensors="pt",
    padding=True
)

# Run zero-shot brand classification
print("Analyzing shoe brand...", flush=True)

with torch.no_grad():
    outputs = model(**inputs)
    scores = outputs.logits_per_image.softmax(dim=1)[0]

# Rank candidate brands by relative similarity
ranked = sorted(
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

print("\n=== AFIS BRAND RECOGNITION ===")
print(f"Image: {IMAGE_PATH.name}")

for index, prediction in enumerate(ranked[:5], start=1):
    print(
        f"{index}. {prediction['brand']}: "
        f"{prediction['relative_score']:.4f}"
    )

# Save predictions for manual validation
metadata = {
    "shoe_id": "shoe_001",
    "camera_id": "gige1",
    "image_file": IMAGE_PATH.name,
    "model": MODEL_NAME,
    "method": "zero_shot_clip",
    "candidate_brands": BRANDS,
    "top_predictions": ranked[:5],
    "validation_status": "pending_manual_review",
    "score_type": "relative_candidate_similarity"
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nBrand recognition completed!")
print(f"Predictions saved: {OUTPUT_PATH}")
