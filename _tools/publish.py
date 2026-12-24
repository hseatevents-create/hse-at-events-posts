#!/usr/bin/env python3
"""Publish the next approved, due post from queue.json to Instagram: a carousel, or a Reel
when the queue item has "type": "reel" (uses <post>/reel.mp4 made by reel.py).

Uses only the official Instagram API with Unified Login (graph.facebook.com); new Meta apps
can no longer use Instagram Login. Standard library only.

Env vars:
  IG_ACCESS_TOKEN  Business Integration System User token from "API setup with Unified login"
  IG_USER_ID       optional; if empty, the first account from me/assigned_instagram_accounts
  BASE_URL         public URL of this folder, e.g. https://raw.githubusercontent.com/<you>/<repo>/main

A queue item with "at": "14:00" (UTC) goes out in the workflow's second daily run, which uses
--timed-only. Any other time needs its own cron line in publish.yml (the evening Reels have theirs). If that run is missed, the next
daily run posts it first.

Usage:
  python3 publish.py --dry-run       # show what would be posted, check images exist; no API calls
  python3 publish.py                 # publish one post (if one is due) and update queue.json
  python3 publish.py --timed-only    # only timed ("at") posts that are due
"""
import datetime, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = Path(__file__).parent / "queue.json"
API = "https://graph.facebook.com/v27.0"  # Unified Login host and version, Meta docs (Nov 2026)


def call(method, path, **params):
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}" if method == "POST" else f"{API}/{path}?{data.decode()}"
    req = urllib.request.Request(url, data=data if method == "POST" else None, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"Instagram API error on {path}: {e.code} {e.read().decode()[:500]}")


def next_due(queue, now, timed_only=False):
    """now: "YYYY-MM-DDTHH:MM" UTC. Timed posts that are due go first; --timed-only takes nothing else."""
    ready = [i for i in queue if i.get("approved") and not i.get("published_id") and not i.get("failed")
             and f'{i["date"]}T{i.get("at", "00:00")}' <= now]
    timed = [i for i in ready if i.get("at")]
    return (timed or ([] if timed_only else ready) or [None])[0]


def main():
    dry = "--dry-run" in sys.argv
    queue = json.loads(QUEUE.read_text())
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M")
    today = now[:10]
    item = next_due(queue, now, timed_only="--timed-only" in sys.argv)
    if not item:
        print("nothing due: no approved, unpublished post dated (and timed) now or earlier")
        return

    folder = ROOT / item["post"]
    post = json.loads((folder / ("reel.json" if (folder / "reel.json").exists() else "post.json")).read_text())
    reel = item.get("type") == "reel"
    files = [folder / "reel.mp4"] if reel else sorted((folder / "slides").glob("*.jpg"))
    if reel:
        assert files[0].exists(), f"{item['post']}: no reel.mp4 (run reel.py)"
    else:
        assert 2 <= len(files) <= 10, f"{item['post']}: need 2-10 JPEG slides, found {len(files)} (run render.py)"
    caption = post["caption"] + "\n\n" + " ".join(post["hashtags"])
    base = os.environ.get("BASE_URL", "https://example.invalid").rstrip("/")
    urls = [f"{base}/{urllib.parse.quote(item['post'])}/{f.relative_to(folder).as_posix()}" for f in files]

    print(f"posting {item['post']} " + ("(reel)" if reel else f"({len(urls)} slides)"))
    if dry:
        print("\n".join(urls))
        print(f"caption: {len(caption)} chars")
        return

    try:
        media_id = publish(urls, caption, reel)
    except SystemExit as e:
        if reel:  # a Reel Instagram won't take must not hold up the carousels behind it; delete "failed" to retry
            item["failed"] = f"{today}: {e}"
            QUEUE.write_text(json.dumps(queue, indent=2) + "\n")
        raise

    item["published_id"], item["published_on"] = media_id, today
    QUEUE.write_text(json.dumps(queue, indent=2) + "\n")
    print(f"published {item['post']} as media {media_id}")


def publish(urls, caption, reel):
    token = os.environ["IG_ACCESS_TOKEN"]
    # with this token /me is a system user, not the Instagram account
    uid = os.environ.get("IG_USER_ID") or call(
        "GET", "me/assigned_instagram_accounts", fields="id,username", access_token=token)["data"][0]["id"]
    if reel:
        # share_to_feed true: shown in the main feed and on the profile grid, not only the Reels tab; thumbnail = frame at 2.5 s (cover fully in)
        container = call("POST", f"{uid}/media", media_type="REELS", video_url=urls[0], caption=caption,
                        share_to_feed="true", thumb_offset="2500", access_token=token)["id"]
    else:
        children = [call("POST", f"{uid}/media", image_url=u, is_carousel_item="true", access_token=token)["id"]
                    for u in urls]
        container = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(children),
                        caption=caption, access_token=token)["id"]
    for _ in range(20 if reel else 10):  # Meta suggests checking once a minute; video takes longer
        status = call("GET", container, fields="status_code", access_token=token)["status_code"]
        if status == "FINISHED":
            break
        if status in ("ERROR", "EXPIRED"):
            sys.exit(f"container {container} failed: {status}")
        time.sleep(30)
    else:
        sys.exit(f"container {container} not ready after {10 if reel else 5} minutes")
    return call("POST", f"{uid}/media_publish", creation_id=container, access_token=token)["id"]


if __name__ == "__main__":
    main()
