#!/usr/bin/env python3
"""Publish queued posts in blog/posts/*.json to Blogger (run by .github/workflows/blogger.yml).

Needs repository secrets BLOGGER_CLIENT_ID, BLOGGER_CLIENT_SECRET, BLOGGER_REFRESH_TOKEN
(see blog/README.md). Each post is created as a draft, then published at its publishAt
time (Blogger schedules it if that time is in the future). Done posts are recorded in
blog/published.json so nothing is posted twice. Standard library only.
"""
import hashlib, html, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "published.json"
API = "https://www.googleapis.com/blogger/v3"
BLOG_URL = os.environ.get("BLOG_URL", "https://network-enthusiast.blogspot.com/")
MAX_AGE_DAYS = 7
PAUSE_S = 30  # older unpublished posts are skipped, not flooded onto the blog
SEO_VERSION = 3  # bump to re-apply enrich() to every published post once
RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/linkedin-media/main/"
AUTHOR = "Shubhanshu Jaiswal"
PERSON = {"@type": "Person", "name": AUTHOR, "url": BLOG_URL.rstrip("/") + "/p/about.html",
          "sameAs": ["https://www.linkedin.com/in/shubhanshu-sharad-jaiswal-1a357017"]}
EXPERT = "Expert Guides"  # menu section for the technical posts


def first_paragraph(content):
    m = re.search(r"<p>(.*?)</p>", content, re.S)
    t = html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""
    return t if len(t) <= 160 else t[:157].rsplit(" ", 1)[0] + "..."


def enrich(name, post, ledger):
    """Content as published: article + FAQ + 'Keep reading' links + JSON-LD (BlogPosting, FAQPage)."""
    body = post["content"]
    faq = post.get("faq", [])
    if faq:
        body += "\n<h2>Frequently asked questions</h2>\n" + "\n".join(
            f"<h3>{html.escape(f['q'])}</h3>\n<p>{html.escape(f['a'])}</p>" for f in faq)
    labels = set(post.get("labels", []))
    earlier = []
    for other, rec in ledger.items():
        if other == name or not rec.get("url") or other > name:
            continue
        try:
            op = json.loads((HERE / "posts" / other).read_text(encoding="utf-8"))
        except FileNotFoundError:
            continue
        if ("-home-" in name) != ("-home-" in other):
            continue  # keep the everyday-help series (<date>-home-*) and the expert posts from linking to each other
        earlier.append((len(labels & set(op.get("labels", []))), other, op["title"], rec["url"]))
    earlier.sort(reverse=True)
    if earlier:
        body += "\n<h2>Keep reading</h2>\n<ul>\n" + "\n".join(
            f'  <li><a href="{u}">{html.escape(t)}</a></li>' for _, _, t, u in earlier[:3]) + "\n</ul>"
    seo = post.get("seo", {})
    article = {"@type": "BlogPosting", "headline": post["title"][:110], "datePublished": post["publishAt"],
               "dateModified": post.get("updated", post["publishAt"]),
               "description": seo.get("description") or first_paragraph(post["content"]),
               "author": PERSON, "inLanguage": "en",
               "keywords": ", ".join([seo.get("keyword", "")] + seo.get("keywords", []) + post.get("labels", [])).strip(", ")}
    if post.get("image"):
        article["image"] = RAW + post["image"]
    graph = [article]
    if faq:
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in faq]})
    data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")
    return body + '\n<script type="application/ld+json">' + data + "</script>"


class ApiError(Exception):
    def __init__(self, code, msg):
        super().__init__(msg); self.code = code


def call(method, url, token=None, body=None, form=None):
    data, headers = None, {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        data = json.dumps(body).encode(); headers["Content-Type"] = "application/json"
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise ApiError(e.code, f"{method} {url.split('?')[0]} -> HTTP {e.code}: {e.read().decode()[:500]}")


def digest(name):
    """Fingerprint of a post's text, so an edited file is sent to Blogger again."""
    f = HERE / "posts" / name
    if not f.exists():
        return None
    p = json.loads(f.read_text(encoding="utf-8"))
    return hashlib.sha256(json.dumps([p["content"], p.get("faq", [])], ensure_ascii=False).encode()).hexdigest()


def seo_todo(ledger):
    """Published posts to update in place: SEO_VERSION changed, or the text in blog/posts/ was edited."""
    return [(n, r) for n, r in sorted(ledger.items())
            if r.get("postId") and r.get("status") in ("LIVE", "SCHEDULED") and digest(n)
            and (r.get("seo", 0) < SEO_VERSION or r.get("hash") != digest(n))]


def refresh_seo(bid, token, ledger):
    """Send enrich()ed content again for the posts in seo_todo()."""
    for i, (name, rec) in enumerate(seo_todo(ledger)):
        try:
            post = json.loads((HERE / "posts" / name).read_text(encoding="utf-8"))
        except FileNotFoundError:
            continue
        if i:
            time.sleep(5)
        try:
            call("PATCH", f"{API}/blogs/{bid}/posts/{rec['postId']}", token,
                 body={"content": enrich(name, post, ledger), "labels": post.get("labels", [])})
        except ApiError as e:
            print(f"::warning::{name}: SEO update failed, will retry next run: {e}")
            if e.code == 429:
                break
            continue
        rec["seo"], rec["hash"] = SEO_VERSION, digest(name)
        LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
        print(f"{name}: SEO update applied")


def sync_labels(bid, token, ledger):
    """Expert posts share the menu label EXPERT: update labels on posts published before they had it (labels only)."""
    for i, (name, rec) in enumerate(expert_todo(ledger)):
        if i:
            time.sleep(5)
        labels = json.loads((HERE / "posts" / name).read_text(encoding="utf-8"))["labels"]
        try:
            call("PATCH", f"{API}/blogs/{bid}/posts/{rec['postId']}", token, body={"labels": labels})
        except ApiError as e:
            print(f"::warning::{name}: label update failed, will retry next run: {e}")
            if e.code == 429:
                break
            continue
        rec["labels"] = labels
        LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
        print(f"{name}: labels set to {labels}")
    for pid, labels in old_todo(ledger):
        time.sleep(5)
        try:
            call("PATCH", f"{API}/blogs/{bid}/posts/{pid}", token, body={"labels": labels})
        except ApiError as e:
            print(f"::warning::old post {pid}: label update failed, will retry next run: {e}")
            break
        ledger["old:" + pid] = {"status": "2014 post", "labels": labels}
        LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
        print(f"old post {pid}: labels set to {labels}")


def old_todo(ledger):
    """Posts written by hand in 2014 (blog/old_labels.json: post id -> labels)."""
    f = HERE / "old_labels.json"
    want = json.loads(f.read_text()) if f.exists() else {}
    return [(i, l) for i, l in want.items() if ledger.get("old:" + i, {}).get("labels") != l]


def expert_todo(ledger):
    out = []
    for name, rec in sorted(ledger.items()):
        f = HERE / "posts" / name
        if rec.get("postId") and rec.get("status") in ("LIVE", "SCHEDULED") and f.exists():
            labels = json.loads(f.read_text(encoding="utf-8")).get("labels", [])
            if EXPERT in labels and rec.get("labels") != labels:
                out.append((name, rec))
    return out


def rewritten_todo(ledger):
    """2014 posts rewritten here: blog/old_posts/<name>.json {"id", "title"} + .html. Updated in place, never created."""
    out = []
    for f in sorted((HERE / "old_posts").glob("*.json")):
        meta, body = json.loads(f.read_text(encoding="utf-8")), f.with_suffix(".html").read_text(encoding="utf-8")
        digest = hashlib.sha256((meta["title"] + body).encode()).hexdigest()
        if ledger.get("old:" + meta["id"], {}).get("hash") != digest:
            out.append((f.stem, meta, body, digest))
    return out


def sync_rewritten(bid, token, ledger):
    for stem, meta, body, digest in rewritten_todo(ledger):
        time.sleep(5)
        try:
            call("PATCH", f"{API}/blogs/{bid}/posts/{meta['id']}", token, body={"title": meta["title"], "content": body})
        except ApiError as e:
            print(f"::warning::old post {stem}: update failed, will retry next run: {e}")
            break
        ledger.setdefault("old:" + meta["id"], {"status": "2014 post"})["hash"] = digest
        LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
        print(f"old post {stem}: rewritten")


def page_todo():
    state = HERE / "published_pages.json"
    done = json.loads(state.read_text()) if state.exists() else {}
    out = []
    for f in sorted((HERE / "pages").glob("*.json")):
        title, body = json.loads(f.read_text())["title"], f.with_suffix(".html").read_text(encoding="utf-8")
        digest = hashlib.sha256((title + body).encode()).hexdigest()
        if done.get(f.stem, {}).get("hash") != digest:
            out.append((f.stem, title, body, digest))
    return out, done, state


def sync_pages(bid, token):
    """Create or update the blog's own pages from blog/pages/*.json + .html. Never deletes."""
    todo, done, state = page_todo()
    for stem, title, body, digest in todo:
        old = done.get(stem)
        url = f"{API}/blogs/{bid}/pages" + (f"/{old['id']}" if old else "")
        r = call("PATCH" if old else "POST", url, token, body={"title": title, "content": body})
        done[stem] = {"id": r["id"], "url": r.get("url", ""), "hash": digest}
        state.write_text(json.dumps(done, indent=2) + "\n")
        print(f"Page: {title} -> {r.get('url', '')}")


def main():
    cid, secret, refresh = (os.environ.get(k, "") for k in
                            ("BLOGGER_CLIENT_ID", "BLOGGER_CLIENT_SECRET", "BLOGGER_REFRESH_TOKEN"))
    ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
    now = datetime.now(timezone.utc)
    pending = []
    for p in sorted((HERE / "posts").glob("*.json")):
        if p.name in ledger:
            continue
        post = json.loads(p.read_text(encoding="utf-8"))
        when = datetime.fromisoformat(post["publishAt"])
        if when < now - timedelta(days=MAX_AGE_DAYS) and not post.get("backfill"):
            ledger[p.name] = {"status": "skipped (older than 7 days)"}
            continue
        pending.append((p, post, when))

    needs_seo = bool(seo_todo(ledger))
    if not pending and not needs_seo and not expert_todo(ledger) and not old_todo(ledger) and not rewritten_todo(ledger) and not page_todo()[0]:
        print("Nothing to publish.")
    elif not (cid and secret and refresh):
        print("::warning::Blogger secrets are not set yet; posts stay queued: "
              + ", ".join(p.name for p, _, _ in pending))
        pending = []
    else:
        token = call("POST", "https://oauth2.googleapis.com/token", form={
            "client_id": cid, "client_secret": secret,
            "refresh_token": refresh, "grant_type": "refresh_token"})["access_token"]
        blog = call("GET", f"{API}/blogs/byurl?url={urllib.parse.quote(BLOG_URL, safe='')}", token)
        bid = blog["id"]
        for name, rec in ledger.items():  # move back-filled posts to their original date
            if rec.get("redate") and rec.get("postId"):
                try:
                    call("PATCH", f"{API}/blogs/{bid}/posts/{rec['postId']}", token,
                         body={"published": rec["publishAt"]})
                    rec.pop("redate"); print(f"{name}: date set to {rec['publishAt']}")
                except ApiError as e:
                    print(f"::warning::{name}: could not set its date: {e}")
                LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
        failed = None
        for i, (p, post, when) in enumerate(pending):
            if i:
                time.sleep(PAUSE_S)  # Blogger rate-limits bursts of new posts
            try:
                # Blogger builds the URL from the title at publish time: publish under the short
                # keyword phrase (clean, keyword-rich URL), then set the real title.
                url_title = post.get("seo", {}).get("url_slug") or post.get("seo", {}).get("keyword") or post["title"]
                draft = call("POST", f"{API}/blogs/{bid}/posts/?isDraft=true", token, body={
                "kind": "blogger#post", "title": url_title,
                "content": enrich(p.name, post, ledger), "labels": post.get("labels", [])})
            except ApiError as e:
                failed = e; break
            q = ""
            if when > now:
                q = "?publishDate=" + urllib.parse.quote(when.isoformat(timespec="seconds"))
            elif post.get("backfill"):
                q = "?publishDate=" + urllib.parse.quote(when.isoformat(timespec="seconds"))
            try:
                done = call("POST", f"{API}/blogs/{bid}/posts/{draft['id']}/publish{q}", token)
            except ApiError as e:
                ledger[p.name] = {"postId": draft["id"], "status": "DRAFT (publish failed)", "publishAt": post["publishAt"]}
                LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
                failed = e; break
            if url_title != post["title"]:
                try:
                    call("PATCH", f"{API}/blogs/{bid}/posts/{done['id']}", token, body={"title": post["title"]})
                except ApiError as e:
                    print(f"::warning::{p.name}: published, but the title is still '{url_title}': {e}")
            ledger[p.name] = {"postId": done.get("id"), "url": done.get("url"),
                              "status": done.get("status"), "publishAt": post["publishAt"], "seo": SEO_VERSION, "hash": digest(p.name),
                              "labels": post.get("labels", [])}
            LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
            print(f"{p.name}: {done.get('status')} {done.get('url')}")

        if not failed:
            refresh_seo(bid, token, ledger)
            sync_labels(bid, token, ledger)
            sync_rewritten(bid, token, ledger)
            sync_pages(bid, token)

        if failed:
            LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
            left = [p.name for p, _, _ in pending if p.name not in ledger]
            kind = "rate limit" if failed.code == 429 else "error"
            print(f"::warning::Stopped on Blogger {kind}; {len(left)} post(s) stay queued for the next run. {failed}")
            if failed.code not in (429, 500, 502, 503):
                LEDGER.write_text(json.dumps(ledger, indent=2) + "\n"); sys.exit(1)

    LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")


if __name__ == "__main__":
    main()
