
import cv2
import numpy as np


def undistort_image(image, calibration_path):
    """Correct lens distortion using camera calibration."""

    if image is None:
        raise ValueError("Input image is empty")

    with np.load(calibration_path) as calibration:
        camera_matrix = calibration["camera_matrix"]
        dist_coeffs = calibration["dist_coeffs"]
        calibration_size = tuple(
            int(x) for x in calibration["image_size"]
        )

    image_size = (image.shape[1], image.shape[0])

    if image_size != calibration_size:
        raise ValueError(
            f"Image resolution {image_size} does not match "
            f"calibration resolution {calibration_size}"
        )

    corrected = cv2.undistort(
        image,
        camera_matrix,
        dist_coeffs,
        None,
        camera_matrix
    )

    return corrected
