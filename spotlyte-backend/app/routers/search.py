from fastapi import APIRouter
from app.scrapers.notjustok import search_notjustok
from app.scrapers.tooxclusive import search_tooxclusive
from app.scrapers.naijaloaded import search_naijaloaded
from app.scrapers.ninejaflaver import search_9jaflaver

router = APIRouter(prefix="/search", tags=["Search"])

SCRAPERS = [
    search_notjustok,
    search_tooxclusive,
    search_naijaloaded,
    search_9jaflaver,
]


def blog_result_to_song(result: dict, query: str) -> dict:
    """
    Convert a simple blog result {source, url} into unified song object.
    We approximate title/artist from the query for now.
    """
    mp3_url = result["url"]
    blog_source = result["source"]

    # Naive parsing – you can improve later by scraping real title text
    approximate_title = query
    approximate_artist = query.split("-")[0].strip() if "-" in query else query

    return {
        "id": mp3_url,
        "title": approximate_title,
        "artist": approximate_artist,
        "cover_url": None,
        "release_date": None,

        "source": "blog",

        # Frontend can call these endpoints with the url param
        "stream_url": f"/stream?url={mp3_url}",
        "download_url": f"/download?url={mp3_url}",
        "video_url": None,

        "preview_url": None,
        "duration": None,

        "extra": {
            "blog_source": blog_source,
            "raw_url": mp3_url
        }
    }


@router.get("/mp3")
def search_mp3(query: str):
    songs = []

    for scraper in SCRAPERS:
        try:
            result = scraper(query)
            if result:
                songs.append(blog_result_to_song(result, query))
        except Exception:
            continue

    return {
        "query": query,
        "count": len(songs),
        "results": songs
    }
