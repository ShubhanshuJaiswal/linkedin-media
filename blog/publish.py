#!/usr/bin/env python3
"""Publish queued posts in blog/posts/*.json to Blogger (run by .github/workflows/blogger.yml).

Needs repository secrets BLOGGER_CLIENT_ID, BLOGGER_CLIENT_SECRET, BLOGGER_REFRESH_TOKEN
(see blog/README.md). Each post is created as a draft, then published at its publishAt
time (Blogger schedules it if that time is in the future). Done posts are recorded in
blog/published.json so nothing is posted twice. Standard library only.
"""
import json, os, sys, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "published.json"
API = "https://www.googleapis.com/blogger/v3"
BLOG_URL = os.environ.get("BLOG_URL", "https://network-enthusiast.blogspot.com/")
MAX_AGE_DAYS = 7  # older unpublished posts are skipped, not flooded onto the blog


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
        raise SystemExit(f"{method} {url.split('?')[0]} -> HTTP {e.code}: {e.read().decode()[:500]}")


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

    if not pending:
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
        for p, post, when in pending:
            draft = call("POST", f"{API}/blogs/{bid}/posts/?isDraft=true", token, body={
                "kind": "blogger#post", "title": post["title"],
                "content": post["content"], "labels": post.get("labels", [])})
            q = ""
            if when > now:
                q = "?publishDate=" + urllib.parse.quote(when.isoformat(timespec="seconds"))
            done = call("POST", f"{API}/blogs/{bid}/posts/{draft['id']}/publish{q}", token)
            ledger[p.name] = {"postId": done.get("id"), "url": done.get("url"),
                              "status": done.get("status"), "publishAt": post["publishAt"]}
            LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
            print(f"{p.name}: {done.get('status')} {done.get('url')}")

    LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")


if __name__ == "__main__":
    main()
