from fastapi import APIRouter
import requests

from app.config import get_spotify_token
from app.scrapers.notjustok import search_notjustok
from app.scrapers.tooxclusive import search_tooxclusive
from app.scrapers.naijaloaded import search_naijaloaded
from app.scrapers.ninejaflaver import search_9jaflaver
from app.routers.youtube import youtube_search_core, youtube_video_to_song
from app.routers.search import blog_result_to_song

router = APIRouter(prefix="/combined", tags=["Combined Search"])

BLOG_SCRAPERS = [
    search_notjustok,
    search_tooxclusive,
    search_naijaloaded,
    search_9jaflaver,
]


def spotify_track_to_song(t: dict) -> dict:
    images = t.get("album", {}).get("images") or []
    cover_url = images[0]["url"] if images else None

    artists = t.get("artists") or []
    artist_names = ", ".join(a["name"] for a in artists) if artists else ""

    return {
        "id": t["id"],
        "title": t["name"],
        "artist": artist_names,
        "cover_url": cover_url,
        "release_date": t.get("album", {}).get("release_date"),

        "source": "spotify",

        "stream_url": None,
        "download_url": None,
        "video_url": None,

        "preview_url": t.get("preview_url"),
        "duration": None,

        "extra": {
            "spotify_url": t.get("external_urls", {}).get("spotify"),
            "album": t.get("album", {}).get("name")
        }
    }


def search_spotify_tracks(query: str, limit: int = 10):
    token = get_spotify_token()
    url = f"https://api.spotify.com/v1/search?q={query}&type=track&limit={limit}"
    headers = {"Authorization": f"Bearer {token}"}
    res = requests.get(url, headers=headers)
    if res.status_code != 200:
        return []

    data = res.json()
    tracks = data.get("tracks", {}).get("items", [])
    return [spotify_track_to_song(t) for t in tracks]


def search_blogs_raw(query: str):
    results = []
    for scraper in BLOG_SCRAPERS:
        try:
            res = scraper(query)
            if res:
                results.append(res)
        except Exception:
            continue
    return results


@router.get("/search")
def combined_search(query: str):
    spotify_songs = search_spotify_tracks(query)
    youtube_raw = youtube_search_core(query)
    youtube_songs = [youtube_video_to_song(v) for v in youtube_raw]

    blog_raw = search_blogs_raw(query)
    blog_songs = [blog_result_to_song(b, query) for b in blog_raw]

    return {
        "query": query,
        "spotify_count": len(spotify_songs),
        "youtube_count": len(youtube_songs),
        "blog_count": len(blog_songs),
        "spotify": spotify_songs,
        "youtube": youtube_songs,
        "blogs": blog_songs
    }
