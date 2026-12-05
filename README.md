
# AFIS — Automated Footwear Inspection System

## Overview

AFIS is a university Senior Design project focused on automated footwear inspection using computer vision and AI.

This repository contains my development work on shoe detection, instance segmentation, image preprocessing, camera calibration research, multi-view image processing, and experimental footwear brand recognition.

The project uses images captured by a five-camera scanning system installed at a footwear recycling facility.

## Camera Configuration

The scanning system uses five cameras:

| Camera | Position |
|---|---|
| gige1 | Upper-right angled camera |
| gige2 | Top-center camera |
| gige3 | Upper-left angled camera |
| cam0 | Under the glass table |
| cam1 | Under the glass table |

Camera resolutions:
- GigE cameras: 5488 × 3672
- Bottom cameras: 4656 × 3496

Each camera capture is accompanied by JSON metadata.

## Implemented Components

### 1. Shoe Detection
- YOLO-World object detection
- Multiple shoe detection per image
- Bounding box generation
- Tiled detection for small objects
- Non-maximum suppression (NMS)
- Detection JSON and preview images

### 2. Instance Segmentation
- MobileSAM segmentation
- Individual shoe masks
- Background removal
- Transparent PNG cutouts
- Segmentation contact sheets
- Manual corrections for difficult cases

### 3. Multi-Camera Preprocessing
- Image and metadata validation
- Camera resolution verification
- Processing images from five cameras
- Organizing outputs by camera and scan
- Preliminary multi-view image matching

### 4. Camera Calibration Research
- OpenCV camera calibration experiments
- Checkerboard corner detection
- Lens distortion correction experiments
- Preliminary image measurement techniques

Calibration of the actual AFIS cameras is still pending.

### 5. Experimental Brand Recognition
- CLIP zero-shot classification
- Multi-view brand classification
- Logo-based recognition experiments
- Few-shot classification using CLIP embeddings
- Ground-truth labeling
- Classification accuracy evaluation

Current experiments focus on Nike, New Balance, and HOKA.

### 6. Preliminary Shoe Measurements
- Outsole contour detection
- Pixel-based length and width estimation
- Experimental reference-scale measurements

Accurate measurements on the real scanning system require camera calibration.

## Project Structure

```text
AFIS-AI/
├── ai/
│   ├── brand_recognition.py
│   ├── multiview_brand_recognition.py
│   ├── brand_logo_recognition.py
│   ├── batch_brand_evaluation.py
│   └── fewshot_brand_recognition.py
│
├── preprocessing/
│   ├── real_shoe_detection.py
│   ├── tiled_shoe_detection.py
│   ├── multi_camera_segmentation.py
│   ├── batch_real_segmentation.py
│   ├── instance_segmentation.py
│   └── calibration/
│
├── config/
│   └── camera_layout.json
│
├── real_scan_preprocessing.py
├── multiview_preprocessing.py
├── visualize_shoe_matches.py
├── measure_outsole.py
├── afis_pipeline.py
└── README.md
```

Additional experimental scripts are included.

## Development Environment

- Windows
- Python 3.13
- Visual Studio Code

Main libraries:
- PyTorch
- OpenCV
- Ultralytics
- Transformers
- NumPy
- Pillow
- rembg

## Getting Started

Clone the repository:

```bash
git clone https://github.com/amirakhmetbekov/afis-ai.git
cd afis-ai
```

Create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install the dependencies required by the scripts you intend to run.

The repository currently contains experimental modules rather than a fully packaged application. Dependency versions and installation procedures still need to be standardized.

## Running Experiments

Some existing scripts can be started using:

```powershell
python real_scan_preprocessing.py
python preprocessing\real_shoe_detection.py
python preprocessing\tiled_shoe_detection.py
python ai\batch_brand_evaluation.py
python ai\fewshot_brand_recognition.py
```

Important: Several scripts currently use local dataset paths and fixed scan IDs. These paths may need adjustment before running on another computer.

## Real Camera Dataset

The initial experiments used a scan captured on November 17, 2026.

Scan ID:

`scan_20261117_123006`

The dataset contains images and JSON metadata from five cameras.

Original images, large datasets, model weights, and generated results are excluded from GitHub.

Team members will need access to the authorized dataset separately to reproduce the experiments.

## Preliminary AI Evaluation Results

| Method | Result |
|---|---|
| CLIP Zero-Shot | 0/5 correct (0%) |
| CLIP Zero-Shot Top-3 | 1/5 correct (20%) |
| CLIP Few-Shot | 2/8 correct (25%) |

The few-shot experiment used leave-one-out evaluation on eight manually labeled shoe images.

These results are preliminary and demonstrate that the current brand recognition methods are not sufficiently reliable for deployment.

The experiments also use different candidate sets and evaluation samples, so their accuracy values are not directly comparable.

More labeled data and specialized models are required.

## Current Limitations

- Brand recognition accuracy is low.
- Automated shoe condition assessment is not yet validated.
- Automatic geometric multi-view matching requires calibration.
- Physical size estimation requires reliable geometric measurements.
- Full 3D shoe reconstruction is not yet implemented.
- Some segmentation masks require manual correction.
- Additional training and evaluation data are needed.

## Future Development

Planned improvements include:

1. Collecting larger footwear image datasets.
2. Calibrating all five cameras.
3. Improving detection and segmentation accuracy.
4. Developing specialized brand recognition models.
5. Implementing footwear condition assessment.
6. Reading shoe size labels using OCR.
7. Improving automatic multi-view matching.
8. Investigating 3D reconstruction.
9. Integrating AI outputs with the AFIS dashboard.

## Project Information

**Project:** Automated Footwear Inspection System (AFIS)

**University:** Florida Atlantic University

**Course:** Senior Design

**Team:** Group 9

**Contributor:** Amir Akhmetbekov

**Project Sponsor:** ATLAS AI LLC

## Notes

This repository contains research prototypes and experimental software developed for the AFIS project.

It is not a production-ready footwear inspection system.

Model predictions should be manually verified before being used for operational decisions.
