import numpy as np
import cv2

def compute_diff(legal_mask, satellite_mask):

    # Proper resize instead of np.resize
    satellite_mask = cv2.resize(
        satellite_mask,
        (legal_mask.shape[1], legal_mask.shape[0]),
        interpolation=cv2.INTER_NEAREST
    )

    encroachment = np.clip(satellite_mask - legal_mask, 0, 1)
    vacancy = np.clip(legal_mask - satellite_mask, 0, 1)

    return encroachment, vacancy
