#!/usr/bin/env python3
"""Turn the day's LinkedIn blog text into a Blogger post queued in blog/posts/.

Usage (from the repo root):
  python3 pipeline/blog_post.py --text posts.md --date 2026-12-22 --slug aws-sse-connect \
      --title "How AWS ... " --image final/blog_image.jpg [--alt "..."]

--text may be the whole posts file (the =====BLOG===== ... =====END===== section is used)
or a file holding only the blog text. Writes:
  blog/images/<date>-<slug>.jpg   (permanent; never deleted by the 4-day media cleanup)
  blog/posts/<date>-<slug>.json   (title, labels, html, publishAt 08:00 Amsterdam)
The GitHub Action .github/workflows/blogger.yml publishes it to Blogger.
"""
import argparse, html, json, re, shutil, sys, unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parent.parent
RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/linkedin-media/main/"


def plain(s):
    # LinkedIn "bold" uses Mathematical Sans-Serif Bold letters; NFKC maps them back to ASCII.
    return unicodedata.normalize("NFKC", s)


def is_heading(line):
    return bool(line) and 0x1D400 <= ord(line[0]) <= 0x1D7FF


def label_from_tag(tag):
    t = tag.lstrip("#")
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", t)


def blog_section(text):
    m = re.search(r"=====BLOG=====\s*\n(.*?)\n=====END=====", text, re.S)
    return (m.group(1) if m else text).strip()


def to_html(text):
    out, labels, bullets = [], [], []

    def flush():
        if bullets:
            out.append("<ul>\n" + "\n".join(f"  <li>{b}</li>" for b in bullets) + "\n</ul>")
            bullets.clear()

    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            flush(); continue
        toks = line.split()
        if toks and all(t.startswith("#") for t in toks):
            flush(); labels += [label_from_tag(t) for t in toks]; continue
        if line.startswith(("• ", "- ", "· ", "→ ")):
            bullets.append(html.escape(plain(line[2:].strip()))); continue
        flush()
        if is_heading(line):
            out.append(f"<h2>{html.escape(plain(line))}</h2>")
        elif line.startswith("Sources:"):
            out.append(f"<p><strong>Sources:</strong> {html.escape(plain(line[8:].strip()))}</p>")
        else:
            out.append(f"<p>{html.escape(plain(line))}</p>")
    flush()
    return "\n".join(out), labels


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--date", required=True, help="posting date YYYY-MM-DD")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--alt", default="")
    ap.add_argument("--time", default="08:00", help="Amsterdam publish time HH:MM")
    ap.add_argument("--backfill", action="store_true", help="past article: publish even if older than 7 days")
    a = ap.parse_args()

    if len(a.title) > 100:
        sys.exit("title longer than 100 characters")
    body = blog_section(Path(a.text).read_text(encoding="utf-8"))
    body_html, labels = to_html(body)
    if not labels:
        sys.exit("no hashtag line found: the blog text must end with its hashtags")

    name = f"{a.date}-{a.slug}"
    img_dir, post_dir = REPO / "blog" / "images", REPO / "blog" / "posts"
    img_dir.mkdir(parents=True, exist_ok=True); post_dir.mkdir(parents=True, exist_ok=True)
    img_path, post_path = img_dir / f"{name}.jpg", post_dir / f"{name}.json"
    if post_path.exists() or img_path.exists():
        sys.exit(f"{name} already exists: use a new slug")
    shutil.copyfile(a.image, img_path)

    alt = html.escape(a.alt or plain(a.title))
    img_html = (f'<div class="separator" style="text-align:center;">'
                f'<img src="{RAW}blog/images/{name}.jpg" alt="{alt}" '
                f'style="max-width:100%;height:auto;" /></div>')
    content = img_html + "\n" + body_html

    hh, mm = map(int, a.time.split(":"))
    y, mo, d = map(int, a.date.split("-"))
    publish_at = datetime(y, mo, d, hh, mm, tzinfo=ZoneInfo("Europe/Amsterdam")).isoformat()

    post = {"date": a.date, "slug": a.slug, "title": plain(a.title), "labels": labels[:8],
            "publishAt": publish_at, "backfill": a.backfill, "image": f"blog/images/{name}.jpg", "content": content}
    post_path.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {post_path.relative_to(REPO)} and {img_path.relative_to(REPO)}; publishAt {publish_at}; labels {post['labels']}")


if __name__ == "__main__":
    main()
