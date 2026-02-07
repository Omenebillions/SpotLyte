from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
import requests

router = APIRouter(prefix="/stream", tags=["Stream"])

@router.get("/")
def stream_audio(url: str):
    def iterfile():
        with requests.get(url, stream=True) as r:
            for chunk in r.iter_content(chunk_size=1024):
                if chunk:
                    yield chunk

    return StreamingResponse(iterfile(), media_type="audio/mpeg")
