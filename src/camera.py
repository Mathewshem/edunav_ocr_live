import threading, time
from typing import Optional
import cv2
import numpy as np
from .utils import rotate_bgr

class CameraManager:
    def __init__(self, index: int = 0, width: int = 640, height: int = 480, rotate: int = 0):
        self.index = index
        self.width = width
        self.height = height
        self.rotate = rotate
        self.cap: Optional[cv2.VideoCapture] = None
        self.frame_lock = threading.Lock()
        self.frame: Optional[np.ndarray] = None
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None

    def start(self, index: Optional[int] = None, width: Optional[int] = None,
              height: Optional[int] = None, rotate: Optional[int] = None):
        if index is not None:  self.index = index
        if width is not None:  self.width = width
        if height is not None: self.height = height
        if rotate is not None: self.rotate = rotate

        if self._thread and self._thread.is_alive():
            return  # already running

        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        t = self._thread
        self._thread = None
        if t:
            t.join(timeout=1.0)
        if self.cap:
            try:
                self.cap.release()
            except Exception:
                pass
            self.cap = None

    def _open(self):
        cap = cv2.VideoCapture(self.index, cv2.CAP_DSHOW)  # CAP_V4L2 on Pi auto-selected
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  self.width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))  # helps on many webcams
        return cap

    def _loop(self):
        self.cap = self._open()
        backoff = 0.1
        while not self._stop.is_set():
            if not self.cap or not self.cap.isOpened():
                time.sleep(backoff)
                try:
                    if self.cap:
                        self.cap.release()
                except Exception:
                    pass
                self.cap = self._open()
                backoff = min(2.0, backoff * 2)
                continue

            backoff = 0.1
            ok, bgr = self.cap.read()
            if not ok:
                time.sleep(0.02)
                continue

            bgr = rotate_bgr(bgr, self.rotate)
            with self.frame_lock:
                self.frame = bgr

    def get_frame(self) -> Optional[np.ndarray]:
        with self.frame_lock:
            return None if self.frame is None else self.frame.copy()
