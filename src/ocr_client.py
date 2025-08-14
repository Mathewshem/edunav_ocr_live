import io, asyncio
import httpx
from typing import Any, Dict, Tuple

async def ocr_image_bytes(base_url: str, img_bytes: bytes, filename: str = "frame.jpg") -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=60.0) as client:
        files = {"file": (filename, io.BytesIO(img_bytes), "image/jpeg")}
        r = await client.post(f"{base_url}/ocr-auto", files=files)
        r.raise_for_status()
        return r.json()
