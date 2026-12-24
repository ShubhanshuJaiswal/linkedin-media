"""Weekly health check of the owner's four blogs. Usage: python3 -B blog/check_blogs.py
Reports pages that fail, posts without a search description, duplicate titles, images without alt text or not loading, and broken links in post bodies.
"""
import re, html, json, urllib.request, urllib.error
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
BLOGS = {"Network Enthusiast": "network-enthusiast", "Finance in Everyday Life": "financeineverydaylife", "One Small Habit a Day": "onesmallhabitaday", "Confessions, Answered": "confessionsanswered"}
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/130 Safari/537.36"}
def get(u, read=True):
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=25) as r: return r.status, r.read().decode("utf-8", "replace") if read else ""
    except urllib.error.HTTPError as e: return e.code, ""
    except Exception as e: return type(e).__name__, ""
seen = {}
for name, sub in BLOGS.items():
    base = f"https://{sub}.blogspot.com"
    feed = json.loads(get(f"{base}/feeds/posts/default?alt=json&max-results=150")[1])["feed"].get("entry", [])
    posts = [(e["title"]["$t"], next(l["href"] for l in e["link"] if l["rel"] == "alternate"), e.get("content", {}).get("$t", "")) for e in feed]
    print(f"\n== {name}: {len(posts)} posts; sitemap {get(base + '/sitemap.xml')[0]}")
    with ThreadPoolExecutor(6) as ex: pages = list(ex.map(lambda p: get(p[1]), posts))
    nodesc = []
    for (t, u, _), (code, h) in zip(posts, pages):
        if code != 200: print("PAGE FAILS", code, u)
        elif not re.search(r"<meta[^>]*name=['\"]description['\"]", h): nodesc.append((t, u))
    print(f"No search description: {len(nodesc)}")
    for t, u in nodesc: print("  -", t, u)
    for t, n in Counter(p[0] for p in posts).items():
        if n > 1: print("DUPLICATE TITLE", n, t)
    links = {}
    for t, u, c in posts:
        for tag in re.findall(r"<img[^>]*>", c):
            if not re.search(r"alt=['\"][^'\"]+", tag): print("IMAGE WITHOUT ALT", u)
        for l in re.findall(r"(?:href|src)=['\"](https?://[^'\"]+)", c): links.setdefault(html.unescape(l), u)
    with ThreadPoolExecutor(8) as ex: codes = list(ex.map(lambda l: get(l, False)[0], links))
    bad = [(c, l, links[l]) for c, l in zip(codes, links) if c in (404, 410)]
    unsure = sum(1 for c in codes if c != 200 and c not in (404, 410))
    print(f"Links checked: {len(links)}; broken: {len(bad)}; could not check (blocked or slow): {unsure}")
    for c, l, u in bad: print("  BROKEN", c, l, "in", u)
