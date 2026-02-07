from .utils import fetch_html

def search_tooxclusive(query):
    url = "https://tooxclusive.com/?s=" + query.replace(" ", "+")
    soup = fetch_html(url)
    if not soup:
        return None

    results = soup.select(".blog-entry-title a")

    for link in results:
        post_page = fetch_html(link.get("href"))
        if not post_page:
            continue

        audio = post_page.find("a", {"class": "mp3-download"})
        if audio:
            return {
                "source": "TooXclusive",
                "url": audio.get("href")
            }

    return None
