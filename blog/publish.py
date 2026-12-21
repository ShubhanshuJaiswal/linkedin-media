#!/usr/bin/env python3
"""Publish queued posts in blog/posts/*.json to Blogger (run by .github/workflows/blogger.yml).

Needs repository secrets BLOGGER_CLIENT_ID, BLOGGER_CLIENT_SECRET, BLOGGER_REFRESH_TOKEN
(see blog/README.md). Each post is created as a draft, then published at its publishAt
time (Blogger schedules it if that time is in the future). Done posts are recorded in
blog/published.json so nothing is posted twice. Standard library only.
"""
import json, os, sys, time, urllib.parse, urllib.request, urllib.error
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "published.json"
API = "https://www.googleapis.com/blogger/v3"
BLOG_URL = os.environ.get("BLOG_URL", "https://network-enthusiast.blogspot.com/")
MAX_AGE_DAYS = 7
PAUSE_S = 30  # older unpublished posts are skipped, not flooded onto the blog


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
                draft = call("POST", f"{API}/blogs/{bid}/posts/?isDraft=true", token, body={
                "kind": "blogger#post", "title": post["title"],
                "content": post["content"], "labels": post.get("labels", [])})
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
            ledger[p.name] = {"postId": done.get("id"), "url": done.get("url"),
                              "status": done.get("status"), "publishAt": post["publishAt"]}
            LEDGER.write_text(json.dumps(ledger, indent=2) + "\n")
            print(f"{p.name}: {done.get('status')} {done.get('url')}")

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
