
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

CUTOUT_DIR = DATA_DIR / "gige2_batch_all"

GROUND_TRUTH_PATH = DATA_DIR / "brand_ground_truth.json"
OUTPUT_PATH = DATA_DIR / "brand_evaluation_results.json"

MODEL_NAME = "openai/clip-vit-base-patch32"

# Candidate brands used for zero-shot classification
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

# Load manually labeled shoe data
with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as file:
    ground_truth = json.load(file)

labels = ground_truth["labels"]

images = []
shoe_ids = []
actual_brands = []

print("Loading labeled shoe images...\n")

for item in labels:
    detection_id = item["detection_id"]
    actual_brand = item["brand"]

    image_path = CUTOUT_DIR / f"{detection_id}_cutout.png"

    if not image_path.exists():
        raise FileNotFoundError(
            f"Missing shoe image: {image_path}"
        )

    # Load transparent shoe cutout
    with Image.open(image_path) as source:
        rgba = source.convert("RGBA")

    # Remove transparent margins
    bbox = rgba.getchannel("A").getbbox()

    if bbox is None:
        raise RuntimeError(
            f"Empty segmentation: {detection_id}"
        )

    rgba = rgba.crop(bbox)

    # Composite the shoe onto a white background
    background = Image.new(
        "RGBA",
        rgba.size,
        (255, 255, 255, 255)
    )

    image = Image.alpha_composite(
        background,
        rgba
    ).convert("RGB")

    images.append(image)
    shoe_ids.append(detection_id)
    actual_brands.append(actual_brand)

    print(f"Loaded: {detection_id} | Actual: {actual_brand}")

# Prepare zero-shot classification prompts
prompts = [
    f"A product photo of a {brand} athletic shoe."
    for brand in BRANDS
]

# Load pretrained CLIP model
print("\nLoading CLIP model...", flush=True)

processor = CLIPProcessor.from_pretrained(MODEL_NAME)
model = CLIPModel.from_pretrained(MODEL_NAME)

model.eval()

# Prepare all shoe images in one batch
inputs = processor(
    text=prompts,
    images=images,
    return_tensors="pt",
    padding=True
)

# Run brand classification
print("Running batch brand recognition...", flush=True)

with torch.inference_mode():
    outputs = model(**inputs)
    scores = torch.softmax(
        outputs.logits_per_image,
        dim=1
    )

# Evaluate predictions against ground truth
results = []
top1_correct = 0
top3_correct = 0

print("\n=== AFIS BRAND EVALUATION ===")

for index, detection_id in enumerate(shoe_ids):
    actual = actual_brands[index]

    ranked_indices = torch.argsort(
        scores[index],
        descending=True
    ).tolist()

    predictions = [
        {
            "brand": BRANDS[brand_index],
            "relative_score": round(
                float(scores[index][brand_index]),
                4
            )
        }
        for brand_index in ranked_indices[:5]
    ]

    predicted = predictions[0]["brand"]

    is_top1_correct = predicted == actual

    is_top3_correct = actual in [
        item["brand"] for item in predictions[:3]
    ]

    if is_top1_correct:
        top1_correct += 1

    if is_top3_correct:
        top3_correct += 1

    results.append({
        "detection_id": detection_id,
        "actual_brand": actual,
        "predicted_brand": predicted,
        "top1_correct": is_top1_correct,
        "top3_correct": is_top3_correct,
        "top5_predictions": predictions
    })

    print(f"\nShoe: {detection_id}")
    print(f"Actual: {actual}")
    print(f"Predicted: {predicted}")
    print(f"Top-1 correct: {is_top1_correct}")
    print(f"Top-3 correct: {is_top3_correct}")

    for prediction in predictions[:3]:
        print(
            f"  {prediction['brand']}: "
            f"{prediction['relative_score']:.4f}"
        )

# Calculate evaluation metrics
total = len(results)

top1_accuracy = (
    100.0 * top1_correct / total if total else 0.0
)

top3_accuracy = (
    100.0 * top3_correct / total if total else 0.0
)

print("\n=== FINAL RESULTS ===")
print(f"Total shoes: {total}")
print(f"Top-1 correct: {top1_correct}/{total}")
print(f"Top-1 accuracy: {top1_accuracy:.2f}%")
print(f"Top-3 correct: {top3_correct}/{total}")
print(f"Top-3 accuracy: {top3_accuracy:.2f}%")

# Save detailed evaluation results
evaluation = {
    "scan_id": SCAN_ID,
    "camera_id": "gige2",
    "model": MODEL_NAME,
    "method": "zero_shot_clip",
    "score_type": "relative_candidate_similarity",
    "candidate_brands": BRANDS,
    "total_shoes": total,
    "top1_correct": top1_correct,
    "top1_accuracy_percent": round(top1_accuracy, 2),
    "top3_correct": top3_correct,
    "top3_accuracy_percent": round(top3_accuracy, 2),
    "evaluation_status": "small_preliminary_test",
    "results": results
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(evaluation, file, indent=4)

print("\nBatch evaluation completed!")
print(f"Results saved: {OUTPUT_PATH}")
