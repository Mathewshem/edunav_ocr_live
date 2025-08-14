import asyncio, time
from typing import Optional
import cv2
import numpy as np
import httpx
from src.config import TTS_BASE

from fastapi import FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import StreamingResponse
#from . import __init__  # (optional, ignore if you don't have one)
from src.config import CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, FRAME_ROTATE, MJPEG_FPS, OCR_BASE
from src.camera import CameraManager
from src.utils import bgr_to_jpeg_bytes
from src.ocr_client import ocr_image_bytes

app = FastAPI(title="EduNav+ OCR-Live", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# Global camera
cam = CameraManager(index=CAMERA_INDEX, width=FRAME_WIDTH, height=FRAME_HEIGHT, rotate=FRAME_ROTATE)

@app.on_event("startup")
async def _on_startup():
    cam.start()

@app.on_event("shutdown")
async def _on_shutdown():
    cam.stop()

@app.get("/health")
def health():
    return {"status": "ok", "camera_running": cam._thread is not None and cam._thread.is_alive()}

@app.post("/live/start")
def live_start(
    index: Optional[int] = Query(None), width: Optional[int] = Query(None),
    height: Optional[int] = Query(None), rotate: Optional[int] = Query(None)
):
    cam.start(index=index, width=width, height=height, rotate=rotate)
    return {"ok": True, "index": cam.index, "width": cam.width, "height": cam.height, "rotate": cam.rotate}

@app.post("/live/stop")
def live_stop():
    cam.stop()
    return {"ok": True}

@app.get("/live/snapshot", responses={200: {"content": {"image/jpeg": {}}}}, response_class=Response)
def live_snapshot():
    frame = cam.get_frame()
    if frame is None:
        raise HTTPException(status_code=503, detail="No camera frame yet")
    return Response(content=bgr_to_jpeg_bytes(frame, 85), media_type="image/jpeg")

@app.get("/live/mjpeg")
def live_mjpeg(fps: int = Query(MJPEG_FPS, ge=1, le=30)):
    boundary = "frame"
    interval = 1.0 / float(fps)

    def gen():
        while True:
            frame = cam.get_frame()
            if frame is None:
                time.sleep(0.05)
                continue
            jpg = bgr_to_jpeg_bytes(frame, 70)
            yield (
                b"--" + boundary.encode() + b"\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Content-Length: " + str(len(jpg)).encode() + b"\r\n\r\n"
                + jpg + b"\r\n"
            )
            time.sleep(interval)

    return StreamingResponse(gen(), media_type=f"multipart/x-mixed-replace; boundary={boundary}")

@app.post("/live/read")
async def live_read(speak: bool = Query(False), rate: int = Query(190)):
    frame = cam.get_frame()
    if frame is None:
        raise HTTPException(status_code=503, detail="No camera frame yet")
    jpg = bgr_to_jpeg_bytes(frame, 85)
    try:
        res = await ocr_image_bytes(OCR_BASE, jpg, "frame.jpg")
        if speak:
            text = (res or {}).get("text") or "No text found."
            async with httpx.AsyncClient(timeout=30.0) as client:
                for chunk in _chunks(text):
                    await client.post(f"{TTS_BASE}/speak", json={"text": chunk, "rate": rate})
        return {"ok": True, "ocr": res, "spoken": bool(speak)}
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"OCR call failed: {e}")



def _chunks(s: str, n: int = 280):
    s = " ".join((s or "").split())
    buf, out, L = [], [], 0
    for w in s.split():
        if L + len(w) + 1 > n and buf:
            out.append(" ".join(buf)); buf=[]; L=0
        buf.append(w); L += len(w) + 1
    if buf: out.append(" ".join(buf))
    return out

