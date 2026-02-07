from .utils import fetch_html

def search_9jaflaver(query):
    search_url = f"https://9jaflaver.com/?s={query.replace(' ', '+')}"
    soup = fetch_html(search_url)
    if not soup:
        return None

    # 9jaflaver posts appear as h2/h3 titles with links
    posts = soup.select("h2 a, h3 a, .entry-title a")

    for post in posts:
        post_url = post.get("href")
        page = fetch_html(post_url)
        if not page:
            continue

        # Check all <a> links for .mp3 files
        links = page.select("a")
        for a in links:
            href = a.get("href")
            if href and href.lower().endswith(".mp3"):
                return {
                    "source": "9jaflaver",
                    "url": href
                }

    return None
