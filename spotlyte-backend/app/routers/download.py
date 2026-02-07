from fastapi import APIRouter
from fastapi.responses import StreamingResponse
import requests

router = APIRouter(prefix="/download", tags=["Download"])

@router.get("/")
def download_mp3(url: str, filename: str = "song.mp3"):
    r = requests.get(url, stream=True)
    return StreamingResponse(
        r.iter_content(chunk_size=1024),
        media_type="audio/mpeg",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
