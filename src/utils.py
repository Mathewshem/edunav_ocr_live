from typing import Optional
import cv2
import numpy as np

def rotate_bgr(img: np.ndarray, deg: int) -> np.ndarray:
    if deg % 360 == 0:
        return img
    if deg % 360 == 90:
        return cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE)
    if deg % 360 == 180:
        return cv2.rotate(img, cv2.ROTATE_180)
    if deg % 360 == 270:
        return cv2.rotate(img, cv2.ROTATE_90_COUNTERCLOCKWISE)
    return img

def bgr_to_jpeg_bytes(img: np.ndarray, quality: int = 80) -> bytes:
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise RuntimeError("JPEG encode failed")
    return buf.tobytes()
