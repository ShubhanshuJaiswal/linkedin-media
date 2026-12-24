"""List live posts on his Blogger blogs that have no search description, with the one already written for them, if any.
Usage: python3 -B blog/missing_descriptions.py [path to a finance-blog clone]   -> JSON list
"""
import json, re, sys, urllib.request, html
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
BLOGS = {"network-enthusiast": "3001778460951866345", "financeineverydaylife": "1606679267071833560", "onesmallhabitaday": "296424209531543397", "confessionsanswered": "1414076415014295029"}
g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/130"}), timeout=30).read().decode("utf-8", "replace")
here = Path(__file__).resolve().parent
dirs = [here / "posts"] + ([Path(sys.argv[1]) / d for d in ("posts", "archive", "habits/posts", "confessions/posts")] if len(sys.argv) > 1 else [])
written = {}
for d in dirs:
    for f in d.glob("*.json"):
        try: j = json.loads(f.read_text(encoding="utf-8"))
        except ValueError: continue
        if isinstance(j, dict) and j.get("title") and j.get("seo", {}).get("description"): written[j["title"].strip()] = j["seo"]["description"].strip()
out = []
for sub, bid in BLOGS.items():
    feed = json.loads(g(f"https://{sub}.blogspot.com/feeds/posts/default?alt=json&max-results=150"))["feed"].get("entry", [])
    posts = [(e["title"]["$t"].strip(), next(l["href"] for l in e["link"] if l["rel"] == "alternate"), e["id"]["$t"].split("post-")[1]) for e in feed]
    with ThreadPoolExecutor(6) as ex: pages = list(ex.map(lambda p: g(p[1]), posts))
    for (t, u, pid), h in zip(posts, pages):
        if not re.search(r"<meta[^>]*name=['\"]description['\"]", h):
            d = written.get(t) or written.get(html.unescape(t)) or ""
            out.append({"blog": sub, "blogId": bid, "postId": pid, "title": t, "url": u, "description": d, "length": len(d)})
print(json.dumps(out, indent=1, ensure_ascii=False))
