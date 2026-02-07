from .utils import fetch_html

def search_notjustok(query):
    search_url = "https://notjustok.com/?s=" + query.replace(" ", "+")
    soup = fetch_html(search_url)
    if not soup:
        return None

    posts = soup.select(".post-data a")

    for p in posts:
        page = fetch_html(p.get("href"))
        if not page:
            continue

        audio_tags = page.find_all("audio")
        for audio in audio_tags:
            src = audio.get("src")
            if src and src.endswith(".mp3"):
                return {
                    "source": "NotJustOk",
                    "url": src
                }
    return None
