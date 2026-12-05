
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

MATCHES_PATH = DATA_DIR / "shoe_matches.json"
OUTPUT_PATH = DATA_DIR / "shoe_001_multiview_brand_predictions.json"

MODEL_NAME = "openai/clip-vit-base-patch32"
SHOE_ID = "shoe_001"

# Ground truth is used for evaluation only
GROUND_TRUTH_BRAND = "New Balance"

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

CAMERAS = ["gige1", "gige2", "gige3"]

# Load manually verified multi-view matches
with open(MATCHES_PATH, "r", encoding="utf-8") as file:
    matching_data = json.load(file)

shoe = next(
    (
        item
        for item in matching_data["matched_shoes"]
        if item["shoe_id"] == SHOE_ID
    ),
    None
)

if shoe is None:
    raise ValueError(f"Shoe not found: {SHOE_ID}")

images = []
image_names = []

# Prepare all matched camera views
for camera_id in CAMERAS:
    view = shoe["views"][camera_id]
    image_path = DATA_DIR / view["cutout_file"]

    if not image_path.exists():
        raise FileNotFoundError(image_path)

    with Image.open(image_path) as source:
        rgba = source.convert("RGBA")

    # Remove transparent margins
    bbox = rgba.getchannel("A").getbbox()

    if bbox is None:
        raise RuntimeError(f"Empty cutout: {image_path}")

    rgba = rgba.crop(bbox)

    # Composite transparent pixels onto white
    background = Image.new(
        "RGBA",
        rgba.size,
        (255, 255, 255, 255)
    )

    rgb = Image.alpha_composite(
        background,
        rgba
    ).convert("RGB")

    images.append(rgb)
    image_names.append(image_path.name)

    print(f"Loaded {camera_id}: {image_path.name}")

# Use the same candidate descriptions as the previous test
prompts = [
    f"A product photo of a {brand} athletic shoe."
    for brand in BRANDS
]

print("\nLoading CLIP...", flush=True)

processor = CLIPProcessor.from_pretrained(MODEL_NAME)
model = CLIPModel.from_pretrained(MODEL_NAME)
model.eval()

# Process all views together
inputs = processor(
    text=prompts,
    images=images,
    return_tensors="pt",
    padding=True
)

print("Running multi-view brand recognition...", flush=True)

with torch.inference_mode():
    outputs = model(**inputs)
    logits = outputs.logits_per_image

# Evaluate each camera separately
view_results = {}

for index, camera_id in enumerate(CAMERAS):
    scores = torch.softmax(logits[index], dim=0)

    ranked_indices = torch.argsort(
        scores,
        descending=True
    ).tolist()

    top_predictions = [
        {
            "brand": BRANDS[i],
            "relative_score": round(
                float(scores[i]),
                4
            )
        }
        for i in ranked_indices[:5]
    ]

    view_results[camera_id] = {
        "image_file": image_names[index],
        "top_predictions": top_predictions
    }

    print(f"\nCamera: {camera_id}")

    for prediction in top_predictions[:3]:
        print(
            f"  {prediction['brand']}: "
            f"{prediction['relative_score']:.4f}"
        )

# Combine image-text similarity logits across views
combined_logits = logits.mean(dim=0)
combined_scores = torch.softmax(combined_logits, dim=0)

ranked_indices = torch.argsort(
    combined_scores,
    descending=True
).tolist()

combined_predictions = [
    {
        "brand": BRANDS[i],
        "relative_score": round(
            float(combined_scores[i]),
            4
        )
    }
    for i in ranked_indices
]

predicted_brand = combined_predictions[0]["brand"]
is_correct = predicted_brand == GROUND_TRUTH_BRAND

print("\n=== MULTI-VIEW BRAND RECOGNITION ===")
print(f"Ground truth: {GROUND_TRUTH_BRAND}")
print(f"Predicted brand: {predicted_brand}")
print(f"Correct prediction: {is_correct}")

print("\nCombined top 5:")

for prediction in combined_predictions[:5]:
    print(
        f"  {prediction['brand']}: "
        f"{prediction['relative_score']:.4f}"
    )

# Save predictions without using ground truth as model input
metadata = {
    "shoe_id": SHOE_ID,
    "ground_truth_brand": GROUND_TRUTH_BRAND,
    "predicted_brand": predicted_brand,
    "prediction_correct": is_correct,
    "model": MODEL_NAME,
    "method": "mean_multiview_clip_logits",
    "score_type": "relative_candidate_similarity",
    "views_used": CAMERAS,
    "individual_view_results": view_results,
    "combined_predictions": combined_predictions[:5],
    "validation_status": "evaluated_against_manual_label"
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nMulti-view recognition completed!")
print(f"Saved: {OUTPUT_PATH}")
