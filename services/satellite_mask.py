import numpy as np
import cv2

def create_satellite_mask(image_path):
    """
    Create binary built-up mask from satellite image.
    Replace this later with NDBI or ML segmentation.
    """

    image = cv2.imread(image_path)

    if image is None:
        raise ValueError("Invalid satellite image")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Simple threshold for built-up detection
    _, mask = cv2.threshold(gray, 150, 1, cv2.THRESH_BINARY)

    return mask.astype(np.uint8)
