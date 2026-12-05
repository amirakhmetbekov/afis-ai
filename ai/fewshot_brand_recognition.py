
from pathlib import Path
import json

import torch
import torch.nn.functional as F
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
SCAN_ID = "scan_20261117_123006"

DATA_DIR = (
    BASE_DIR / "data" / "processed" /
    "real_scans" / SCAN_ID
)

CUTOUT_DIR = DATA_DIR / "gige2_batch_all"
GROUND_TRUTH_PATH = DATA_DIR / "brand_ground_truth.json"
OUTPUT_PATH = DATA_DIR / "fewshot_brand_results.json"

MODEL_NAME = "openai/clip-vit-base-patch32"

# Load manually labeled shoes
with open(GROUND_TRUTH_PATH, "r", encoding="utf-8") as file:
    ground_truth = json.load(file)

labels = ground_truth["labels"]

if len(labels) < 2:
    raise ValueError("At least two labeled images are required")

images = []
detection_ids = []
actual_brands = []

print("Loading labeled shoe images...", flush=True)

for item in labels:
    detection_id = item["detection_id"]
    brand = item["brand"]

    image_path = CUTOUT_DIR / f"{detection_id}_cutout.png"

    if not image_path.exists():
        raise FileNotFoundError(f"Missing image: {image_path}")

    # Load and crop the transparent shoe image
    with Image.open(image_path) as source:
        rgba = source.convert("RGBA")

    bbox = rgba.getchannel("A").getbbox()

    if bbox is None:
        raise RuntimeError(f"Empty mask: {detection_id}")

    rgba = rgba.crop(bbox)

    # Composite the shoe onto a white background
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
    detection_ids.append(detection_id)
    actual_brands.append(brand)

    print(f"Loaded: {detection_id} | Brand: {brand}")

if len(set(detection_ids)) != len(detection_ids):
    raise ValueError("Duplicate detection IDs found")

brands = sorted(set(actual_brands))

# Every brand needs at least two examples for leave-one-out
for brand in brands:
    count = actual_brands.count(brand)

    if count < 2:
        raise ValueError(
            f"Brand {brand} requires at least two examples"
        )

# Load the pretrained CLIP model
print("\nLoading CLIP...", flush=True)

processor = CLIPProcessor.from_pretrained(MODEL_NAME)
model = CLIPModel.from_pretrained(MODEL_NAME)
model.eval()

# Generate image embeddings
print("Extracting image embeddings...", flush=True)

inputs = processor(
    images=images,
    text=["A photograph of an athletic shoe."],
    return_tensors="pt",
    padding=True
)

with torch.inference_mode():
    outputs = model(**inputs)
    embeddings = outputs.image_embeds

# Normalize embeddings for cosine similarity
embeddings = F.normalize(embeddings, dim=-1).cpu()

print("\n=== AFIS FEW-SHOT BRAND RECOGNITION ===")

results = []
correct_count = 0

# Evaluate each shoe without using itself as a reference
for test_index, detection_id in enumerate(detection_ids):
    actual_brand = actual_brands[test_index]
    test_embedding = embeddings[test_index]

    similarities = {}

    for brand in brands:
        # Exclude the test image from its own reference group
        reference_indices = [
            index
            for index, label in enumerate(actual_brands)
            if label == brand and index != test_index
        ]

        if not reference_indices:
            continue

        # Calculate the mean embedding for each brand
        reference_embeddings = embeddings[reference_indices]

        brand_prototype = reference_embeddings.mean(
            dim=0,
            keepdim=True
        )

        brand_prototype = F.normalize(
            brand_prototype,
            dim=-1
        )[0]

        # Calculate cosine similarity
        similarity = torch.dot(
            test_embedding,
            brand_prototype
        ).item()

        similarities[brand] = round(similarity, 4)

    # Rank brands by visual similarity
    ranked = sorted(
        similarities.items(),
        key=lambda item: item[1],
        reverse=True
    )

    predicted_brand = ranked[0][0]
    is_correct = predicted_brand == actual_brand

    if is_correct:
        correct_count += 1

    print(f"\nShoe: {detection_id}")
    print(f"Actual brand: {actual_brand}")
    print(f"Predicted brand: {predicted_brand}")
    print(f"Correct: {is_correct}")

    for brand, similarity in ranked:
        print(f"  {brand}: {similarity:.4f}")

    results.append({
        "detection_id": detection_id,
        "actual_brand": actual_brand,
        "predicted_brand": predicted_brand,
        "correct": is_correct,
        "cosine_similarities": similarities
    })

# Calculate leave-one-out accuracy
total = len(results)
accuracy = 100.0 * correct_count / total

print("\n=== FINAL RESULTS ===")
print(f"Total shoes: {total}")
print(f"Correct predictions: {correct_count}/{total}")
print(f"Accuracy: {accuracy:.2f}%")

# Save evaluation results
metadata = {
    "scan_id": SCAN_ID,
    "camera_id": "gige2",
    "model": MODEL_NAME,
    "method": "leave_one_out_brand_prototypes",
    "feature_type": "clip_image_embeddings",
    "similarity_metric": "cosine_similarity",
    "brands": brands,
    "total_images": total,
    "correct_predictions": correct_count,
    "accuracy_percent": round(accuracy, 2),
    "evaluation_status": "small_preliminary_test",
    "results": results
}

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nFew-shot evaluation completed!")
print(f"Results saved: {OUTPUT_PATH}")
