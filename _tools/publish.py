#!/usr/bin/env python3
"""Publish the next approved, due post from queue.json to Instagram as a carousel.

Uses only the official Instagram API (Instagram Login, graph.instagram.com). Standard library only.

Env vars:
  IG_ACCESS_TOKEN  long-lived Instagram user token (60 days, refresh monthly)
  IG_USER_ID       your Instagram professional account id
  BASE_URL         public URL of this folder, e.g. https://raw.githubusercontent.com/<you>/<repo>/main

Usage:
  python3 publish.py --dry-run   # show what would be posted, check images exist; no API calls
  python3 publish.py             # publish one post (if one is due) and update queue.json
  python3 publish.py --refresh   # print a refreshed long-lived token (put it back in your secret)
"""
import datetime, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = Path(__file__).parent / "queue.json"
API = "https://graph.instagram.com/v27.0"  # version from Meta's content publishing docs (Oct 2026)


def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}" if method == "POST" else f"{API}/{path}?{data.decode()}"
    req = urllib.request.Request(url, data=data if method == "POST" else None, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram API error on {path}: {e.code} {e.read().decode()[:500]}")


def next_due(queue, today):
    for item in queue:
        if item.get("approved") and not item.get("published_id") and item["date"] <= today:
            return item
    return None


def main():
    if "--refresh" in sys.argv:
        r = call("GET", "refresh_access_token", grant_type="ig_refresh_token",
                 access_token=os.environ["IG_ACCESS_TOKEN"])
        print(r["access_token"])  # expires_in ≈ 60 days
        return

    dry = "--dry-run" in sys.argv
    queue = json.loads(QUEUE.read_text())
    today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
    item = next_due(queue, today)
    if not item:
        print("nothing due: no approved, unpublished post dated today or earlier")
        return

    folder = ROOT / item["post"]
    post = json.loads((folder / "post.json").read_text())
    jpgs = sorted((folder / "slides").glob("*.jpg"))
    assert 2 <= len(jpgs) <= 10, f"{item['post']}: need 2-10 JPEG slides, found {len(jpgs)} (run render.py)"
    caption = post["caption"] + "\n\n" + " ".join(post["hashtags"])
    base = os.environ.get("BASE_URL", "https://example.invalid").rstrip("/")
    urls = [f"{base}/{urllib.parse.quote(item['post'])}/slides/{j.name}" for j in jpgs]

    print(f"posting {item['post']} ({len(urls)} slides)")
    if dry:
        print("\n".join(urls))
        print(f"caption: {len(caption)} chars")
        return

    token, uid = os.environ["IG_ACCESS_TOKEN"], os.environ["IG_USER_ID"]
    children = [call("POST", f"{uid}/media", image_url=u, is_carousel_item="true", access_token=token)["id"]
                for u in urls]
    carousel = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(children),
                    caption=caption, access_token=token)["id"]
    for _ in range(10):  # Meta suggests checking once a minute, max 5 minutes
        status = call("GET", carousel, fields="status_code", access_token=token)["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"container {carousel} failed: {status}")
        time.sleep(30)
    else:
        sys.exit(f"container {carousel} not ready after 5 minutes")
    media_id = call("POST", f"{uid}/media_publish", creation_id=carousel, access_token=token)["id"]

    item["published_id"], item["published_on"] = media_id, today
    QUEUE.write_text(json.dumps(queue, indent=2) + "\n")
    print(f"published {item['post']} as media {media_id}")


if __name__ == "__main__":
    main()
