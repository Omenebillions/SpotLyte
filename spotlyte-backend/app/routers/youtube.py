from fastapi import APIRouter
import requests
import random

router = APIRouter(prefix="/youtube", tags=["YouTube"])

# YouTube InnerTube API details
SEARCH_URL = "https://m.youtube.com/youtubei/v1/search?key=AIzaSyAO_FJ2SlqU8QIlCOxTjgXL6wX6VdB3V0s"
HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/json",
    "Accept-Language": "en-US,en;q=0.9"
}

# --- HELPER FUNCTIONS ---

def extract_videos_recursive(obj, results):
    """Recursively extract videoRenderers anywhere in the JSON."""
    if isinstance(obj, dict):
        if "videoRenderer" in obj:
            vr = obj["videoRenderer"]
            video_id = vr.get("videoId")
            if not video_id: return

            title = vr.get("title", {}).get("runs", [{}])[0].get("text", "")
            thumbnail = vr.get("thumbnail", {}).get("thumbnails", [{}])[-1].get("url")
            channel = vr.get("ownerText", {}).get("runs", [{}])[0].get("text", "")
            duration = vr.get("lengthText", {}).get("simpleText", "0:00")
            views = vr.get("viewCountText", {}).get("simpleText", "0 views")

            results.append({
                "videoId": video_id,
                "title": title,
                "thumbnail": thumbnail,
                "channel": channel,
                "duration": duration,
                "views": views,
            })
        else:
            for key in obj:
                extract_videos_recursive(obj[key], results)
    elif isinstance(obj, list):
        for item in obj:
            extract_videos_recursive(item, results)

def youtube_search_core(query: str):
    """Core reusable search function that returns raw YouTube video dicts."""
    payload = {
        "query": query,
        "context": {
            "client": {
                "hl": "en", "gl": "US", "clientName": "WEB", "clientVersion": "2.20201021.03.00"
            }
        }
    }
    try:
        response = requests.post(SEARCH_URL, headers=HEADERS, json=payload)
        if response.status_code != 200: return []
        data = response.json()
        results = []
        extract_videos_recursive(data, results)
        return results
    except Exception:
        return []

def youtube_video_to_song(v: dict) -> dict:
    """Convert raw YouTube video info to unified SpotLyte song object."""
    video_id = v["videoId"]
    return {
        "id": video_id,
        "title": v["title"],
        "artist": v["channel"],
        "cover_url": v["thumbnail"],
        "source": "youtube",
        "video_url": f"https://www.youtube.com/watch?v={video_id}",
        "duration": v.get("duration"),
        "extra": {"views": v.get("views")}
    }

# --- API ENDPOINTS ---

@router.get("/auto-feed")
def youtube_auto_feed():
    """Structured Feed for the Auto-Display Home Screen."""
    # 1. Fetch Data for different sections
    new_hits_raw = youtube_search_core("latest afrobeats official music videos 2026")
    vintage_5_raw = youtube_search_core("top afrobeats hits 2021")
    vintage_10_raw = youtube_search_core("top afrobeats hits 2016")

    # 2. Format into the SpotLyte Schema
    sections = [
        {
            "title": "Today's SpotLyte",
            "data": [youtube_video_to_song(v) for v in new_hits_raw[:10]]
        },
        {
            "title": "5 Years Ago Today (2021)",
            "data": [youtube_video_to_song(v) for v in vintage_5_raw[:8]]
        },
        {
            "title": "Classic SpotLyte (2016)",
            "data": [youtube_video_to_song(v) for v in vintage_10_raw[:8]]
        }
    ]

    return {
        "status": "success",
        "sections": sections
    }

@router.get("/search")
def youtube_search(query: str):
    raw_videos = youtube_search_core(query)
    return {"results": [youtube_video_to_song(v) for v in raw_videos]}

@router.get("/trending")
def youtube_trending(topic: str = "afrobeats"):
    query = f"{topic} official video"
    raw_videos = youtube_search_core(query)
    return {"results": [youtube_video_to_song(v) for v in raw_videos]}