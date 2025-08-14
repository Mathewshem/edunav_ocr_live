import os

def _int(name: str, default: int | None):
    try:
        v = os.getenv(name)
        return default if v in (None, "", "None") else int(v)
    except Exception:
        return default

OCR_BASE   = os.getenv("OCR_BASE", "http://127.0.0.1:8000")
TTS_BASE   = os.getenv("TTS_BASE", "http://127.0.0.1:8020")

CAMERA_INDEX = _int("CAMERA_INDEX", 0)
FRAME_WIDTH  = _int("FRAME_WIDTH", 640)
FRAME_HEIGHT = _int("FRAME_HEIGHT", 480)
FRAME_ROTATE = _int("FRAME_ROTATE", 0)   # 0/90/180/270

MJPEG_FPS    = _int("MJPEG_FPS", 8)
