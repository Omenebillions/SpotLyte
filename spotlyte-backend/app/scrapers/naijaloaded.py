from .utils import fetch_html

def search_naijaloaded(query):
    url = f"https://www.naijaloaded.com.ng/?s={query.replace(' ', '+')}"
    soup = fetch_html(url)
    if not soup:
        return None

    posts = soup.select(".post-title a")

    for post in posts:
        page = fetch_html(post.get("href"))
        if not page:
            continue

        links = page.select("a")
        for a in links:
            href = a.get("href")
            if href and href.endswith(".mp3"):
                return {
                    "source": "Naijaloaded",
                    "url": href
                }
    return None
