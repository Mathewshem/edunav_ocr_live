# EduNav+ OCR Live

Live camera stream + one-tap OCR using your existing OCR Auto service.

## Endpoints
- `GET /health` – status
- `POST /live/start?index=0&width=640&height=480&rotate=0` – start/restart camera
- `POST /live/stop` – stop camera
- `GET /live/snapshot` – single JPEG snapshot
- `GET /live/mjpeg` – MJPEG stream (view in browser)
- `POST /live/read` – capture current frame → send to OCR `/ocr-auto` → JSON

## Run (Windows dev)
```bash
pip install -r requirements.txt
uvicorn api.main:app --host 0.0.0.0 --port 8030 --reload
