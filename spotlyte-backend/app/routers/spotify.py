from fastapi import APIRouter
import requests
from datetime import datetime, timedelta
from app.config import get_spotify_token

router = APIRouter(prefix="/spotify", tags=["Spotify"])


def album_to_song(album: dict) -> dict:
    """Convert a Spotify album item into unified SpotLyte song object."""
    images = album.get("images") or []
    cover_url = images[0]["url"] if images else None

    artists = album.get("artists") or []
    artist_names = ", ".join(a["name"] for a in artists) if artists else ""

    return {
        "id": album["id"],
        "title": album["name"],
        "artist": artist_names,
        "cover_url": cover_url,
        "release_date": album.get("release_date"),

        "source": "spotify",

        "stream_url": None,          # playback handled via Spotify client / frontend
        "download_url": None,
        "video_url": None,

        "preview_url": None,         # we’re using album endpoint, no preview here
        "duration": None,

        "extra": {
            "spotify_url": album.get("external_urls", {}).get("spotify")
        }
    }


def fetch_new_releases(limit: int = 50):
    token = get_spotify_token()
    url = f"https://api.spotify.com/v1/browse/new-releases?limit={limit}"
    headers = {"Authorization": f"Bearer {token}"}

    res = requests.get(url, headers=headers)
    res.raise_for_status()
    data = res.json()

    albums = data.get("albums", {}).get("items", [])
    return albums


@router.get("/new-releases")
def get_new_releases(limit: int = 50):
    albums = fetch_new_releases(limit)
    songs = [album_to_song(a) for a in albums]
    return songs


@router.get("/new-releases/daily")
def get_daily_releases(limit: int = 50):
    albums = fetch_new_releases(limit)

    now = datetime.utcnow()
    cutoff = now - timedelta(hours=48)

    results = []
    for album in albums:
        release_date = album.get("release_date")
        try:
            dt = datetime.strptime(release_date, "%Y-%m-%d")
        except Exception:
            continue

        if dt >= cutoff:
            results.append(album_to_song(album))

    return results


@router.get("/new-releases/weekly")
def get_weekly_releases(limit: int = 50):
    albums = fetch_new_releases(limit)

    now = datetime.utcnow()
    cutoff = now - timedelta(days=7)

    results = []
    for album in albums:
        release_date = album.get("release_date")
        try:
            dt = datetime.strptime(release_date, "%Y-%m-%d")
        except Exception:
            continue

        if dt >= cutoff:
            results.append(album_to_song(album))

    return results


@router.get("/new-releases/monthly")
def get_monthly_releases(limit: int = 50):
    albums = fetch_new_releases(limit)

    now = datetime.utcnow()
    cutoff = now - timedelta(days=30)

    results = []
    for album in albums:
        release_date = album.get("release_date")
        try:
            dt = datetime.strptime(release_date, "%Y-%m-%d")
        except Exception:
            continue

        if dt >= cutoff:
            results.append(album_to_song(album))

    return results
