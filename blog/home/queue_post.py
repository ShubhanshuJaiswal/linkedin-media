"""Queue an everyday-help post for Blogger.  Usage (repo root): python3 blog/home/queue_post.py draft.json body.html
draft.json: {"series": "wifi" | "computer" | "new","date","slug","title","labels":[...],"alt","cover":{...},"seo":{"keyword","keywords","description","url_slug"},"faq":[{"q","a"}]}
Publishes at 14:00 Amsterdam (morning in the US). blog/publish.py adds the FAQ, Keep reading and structured data: leave them out of body.html.
"""
import html, json, re, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
sys.path.insert(0, str(Path(__file__).parent))
from make_cover import draw
B = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/linkedin-media/main/"
SERIES = {"wifi": ("Home Networking", "Home network help"), "computer": ("Computer Help", "Computer help"), "new": ("New Tech Explained", "New tech explained")}
STYLE = {'class="lede"': 'style="font-size:1.2em"', 'class="quick"': 'style="background:#fdf3e6;border-left:5px solid #cc6611;padding:8px 18px;margin:20px 0"',
         "<table>": '<table style="border-collapse:collapse;width:100%">', "<th>": '<th style="text-align:left;padding:8px;border-bottom:2px solid #cc6611">',
         "<td>": '<td style="padding:8px;border-bottom:1px solid #ead9c4;vertical-align:top">', 'class="sources"': 'style="font-size:.9em;color:#555"'}
d, body = json.load(open(sys.argv[1])), Path(sys.argv[2]).read_text(encoding="utf-8")
assert len(d["title"]) <= 90 and 110 <= len(d["seo"]["description"]) <= 150, "title <= 90, description 110-150 characters"
assert not re.search(r"<h1|<script|Frequently asked", body), "body.html: no h1, script or FAQ"
name = f"{d['date']}-home-{d['slug']}"
post = B / "posts" / f"{name}.json"
assert not post.exists(), f"{name} already exists"
label, footer = SERIES[d["series"]]
draw(d["cover"], B / "images" / f"{name}.jpg", footer)
for a, b in STYLE.items(): body = body.replace(a, b)
img = f'<div class="separator" style="text-align:center;"><img src="{RAW}blog/images/{name}.jpg" alt="{html.escape(d["alt"])}" style="max-width:100%;height:auto;" /></div>'
y, m, dd = map(int, d["date"].split("-"))
labels = list(dict.fromkeys([label] + d["labels"]))[:6]
post.write_text(json.dumps({"date": d["date"], "slug": "home-" + d["slug"], "title": d["title"], "labels": labels,
    "publishAt": datetime(y, m, dd, 14, 0, tzinfo=ZoneInfo("Europe/Amsterdam")).isoformat(), "backfill": False, "blogOnly": True,
    "image": f"blog/images/{name}.jpg", "content": f'{img}\n<div style="font-size:16px;line-height:1.6">\n{body}\n</div>', "seo": d["seo"], "faq": d["faq"]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("queued", post)
