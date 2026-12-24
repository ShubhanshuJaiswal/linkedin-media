#!/usr/bin/env python3
"""Turn the day's LinkedIn blog text into a Blogger post queued in blog/posts/.

The article itself is a separate, longer text written for the blog (--article, light Markdown, see blog_body.py).
The LinkedIn text (--text) only supplies the Sources line and the hashtags (labels).

Usage (from the repo root):
  python3 pipeline/blog_post.py --article article.md --text posts.md --date 2026-12-22 --slug aws-sse-connect \
      --title "How AWS ... " --image final/blog_image.jpg [--alt "..."] \
      [--keyword "aws privatelink" --keywords "a, b, c" --description "..." --url-slug "..." --faq faq.txt]

--text may be the whole posts file (the =====BLOG===== ... =====END===== section is used)
or a file holding only the blog text. Writes:
  blog/images/<date>-<slug>.jpg   (permanent; never deleted by the 4-day media cleanup)
  blog/posts/<date>-<slug>.json   (title, labels, html, publishAt 08:00 Amsterdam)
The GitHub Action .github/workflows/blogger.yml publishes it to Blogger, adding the FAQ section,
"Keep reading" links and structured data at publish time (see blog/publish.py and PIPELINE.md "Blog SEO").
--faq is a text file of blocks "Q: question" / "A: answer" (one line each), separated by blank lines.
"""
import argparse, html, json, re, shutil, sys, unicodedata
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import blog_body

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


def link_sources(content, path):
    """Turn names in the Sources paragraph into links. File lines: exact words as in the Sources line | https://url"""
    head, mark, tail = content.rpartition("<p><strong>Sources:</strong>")
    if not mark:
        raise SystemExit("--source-links given, but the text has no 'Sources:' line")
    for line in open(path, encoding="utf-8"):
        words, sep, url = line.strip().rpartition(" | ")
        if not sep:
            continue
        words = html.escape(words.strip())
        if not url.startswith("https://") or words not in tail:
            raise SystemExit(f"source link not usable (words must match the Sources line, https only): {line.strip()}")
        tail = tail.replace(words, f'<a href="{html.escape(url)}">{words}</a>', 1)
    return head + mark + tail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--article", required=True, help="the blog version, 600-900 words of light Markdown (see blog_body.py)")
    ap.add_argument("--text", required=True, help="the LinkedIn text: only its Sources line and hashtags are used")
    ap.add_argument("--date", required=True, help="posting date YYYY-MM-DD")
    ap.add_argument("--slug", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--image", required=True)
    ap.add_argument("--alt", default="")
    ap.add_argument("--time", default="08:00", help="Amsterdam publish time HH:MM")
    ap.add_argument("--backfill", action="store_true", help="past article: publish even if older than 7 days")
    ap.add_argument("--keyword", default="", help="primary search phrase (see blog/KEYWORDS.md)")
    ap.add_argument("--keywords", default="", help="comma-separated secondary phrases")
    ap.add_argument("--description", default="", help="140-160 character search description")
    ap.add_argument("--url-slug", default="", help="short phrase the Blogger URL is built from")
    ap.add_argument("--faq", default="", help="file of Q:/A: pairs")
    ap.add_argument("--source-links", default="", help="file of 'words from the Sources line | https://url' lines")
    a = ap.parse_args()

    if len(a.title) > 100:
        sys.exit("title longer than 100 characters")
    body = blog_section(Path(a.text).read_text(encoding="utf-8"))
    body_html, labels = to_html(body)
    article = Path(a.article).read_text(encoding="utf-8")
    bad = blog_body.problems(article)
    if bad:
        sys.exit("--article is not ready: " + "; ".join(bad))
    sources = [l for l in body_html.splitlines() if l.startswith("<p><strong>Sources:")]
    if not sources:
        sys.exit("no 'Sources:' line in --text")
    body_html = blog_body.to_html(article) + "\n" + sources[-1]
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
    if a.source_links:
        content = link_sources(content, a.source_links)

    hh, mm = map(int, a.time.split(":"))
    y, mo, d = map(int, a.date.split("-"))
    publish_at = datetime(y, mo, d, hh, mm, tzinfo=ZoneInfo("Europe/Amsterdam")).isoformat()

    faq = []
    if a.faq:
        q = None
        for line in Path(a.faq).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line.startswith("Q:"):
                q = plain(line[2:].strip())
            elif line.startswith("A:") and q:
                faq.append({"q": q, "a": plain(line[2:].strip())}); q = None
    if a.description and not 70 <= len(a.description) <= 170:
        sys.exit("description should be 140-160 characters")
    seo = {k: v for k, v in {"keyword": a.keyword.strip(),
                             "keywords": [k.strip() for k in a.keywords.split(",") if k.strip()],
                             "description": a.description.strip(), "url_slug": a.url_slug.strip()}.items() if v}

    post = {"date": a.date, "slug": a.slug, "title": plain(a.title), "labels": ["Expert Guides"] + [l for l in labels if l != "Expert Guides"][:7],  # menu section
            "publishAt": publish_at, "backfill": a.backfill, "image": f"blog/images/{name}.jpg", "content": content}
    if seo:
        post["seo"] = seo
    if faq:
        post["faq"] = faq
    post_path.write_text(json.dumps(post, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {post_path.relative_to(REPO)} and {img_path.relative_to(REPO)}; publishAt {publish_at}; labels {post['labels']}; seo {seo or '-'}; faq {len(faq)}")


if __name__ == "__main__":
    main()
