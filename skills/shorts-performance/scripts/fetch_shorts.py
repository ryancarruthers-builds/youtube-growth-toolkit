#!/usr/bin/env python3
"""
Fetch every Short on a channel (up to --limit) with full metadata and transcripts.

    python3 fetch_shorts.py @handle --out shorts/@handle/ [--limit 100] [--no-transcripts]

Writes <out>/shorts.jsonl, one Short per line:
    id, url, title, description, upload_date, age_days, duration, views, likes, comments,
    hashtags, transcript (plain text, or "" when none is available)

Needs: pip install yt-dlp youtube-transcript-api
"""
import argparse
import datetime as dt
import json
import re
import sys
import time
from pathlib import Path

try:
    import yt_dlp
except ImportError:
    sys.exit("Missing yt-dlp. Run: pip install yt-dlp youtube-transcript-api")

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    YouTubeTranscriptApi = None


def shorts_url(raw):
    raw = raw.strip().rstrip("/")
    if raw.startswith("@"):
        return f"https://www.youtube.com/{raw}/shorts"
    if "youtube.com" not in raw:
        return f"https://www.youtube.com/@{raw}/shorts"
    raw = re.sub(r"/(videos|shorts|streams|featured)$", "", raw)
    return raw + "/shorts"


def list_ids(url, limit):
    opts = {"quiet": True, "no_warnings": True, "extract_flat": "in_playlist",
            "playlistend": limit, "skip_download": True}
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(url, download=False)
    return [e["id"] for e in (info.get("entries") or []) if e and e.get("id")]


def transcript(vid):
    if YouTubeTranscriptApi is None:
        return ""
    try:
        tl = YouTubeTranscriptApi().list(vid)
        try:
            t = tl.find_manually_created_transcript(["en", "en-US", "en-GB"])
        except Exception:  # noqa: BLE001
            t = tl.find_generated_transcript(["en", "en-US", "en-GB"])
        text = " ".join(e.text.replace("\n", " ").strip() for e in t.fetch() if e.text)
        return re.sub(r"\[(music|applause|laughter)\]\s*", "", text, flags=re.I).strip()
    except Exception:  # noqa: BLE001
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("channel", help="@handle or channel URL")
    ap.add_argument("--out", required=True)
    ap.add_argument("--limit", type=int, default=100, help="most recent N Shorts (default 100)")
    ap.add_argument("--no-transcripts", action="store_true")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    url = shorts_url(a.channel)
    print(f"Listing Shorts at {url}")
    ids = list_ids(url, a.limit)
    if not ids:
        sys.exit(f"No Shorts found at {url}")
    print(f"{len(ids)} Shorts. Fetching metadata{'' if a.no_transcripts else ' and transcripts'}…")

    today = dt.date.today()
    rows, opts = [], {"quiet": True, "no_warnings": True, "skip_download": True}
    with yt_dlp.YoutubeDL(opts) as y:
        for i, vid in enumerate(ids, 1):
            try:
                info = y.extract_info(f"https://www.youtube.com/shorts/{vid}", download=False)
            except Exception as e:  # noqa: BLE001
                print(f"  skip {vid}: {e}")
                continue
            ud = info.get("upload_date") or ""
            age = (today - dt.datetime.strptime(ud, "%Y%m%d").date()).days if ud else None
            desc = info.get("description") or ""
            rows.append({
                "id": vid,
                "url": f"https://www.youtube.com/shorts/{vid}",
                "title": (info.get("title") or "").strip(),
                "description": desc,
                "upload_date": f"{ud[:4]}-{ud[4:6]}-{ud[6:]}" if ud else "",
                "age_days": age,
                "duration": info.get("duration") or 0,
                "views": info.get("view_count") or 0,
                "likes": info.get("like_count") or 0,
                "comments": info.get("comment_count") or 0,
                "hashtags": re.findall(r"#\w+", desc),
                "transcript": "" if a.no_transcripts else transcript(vid),
            })
            if i % 10 == 0:
                print(f"  {i}/{len(ids)}")
            time.sleep(0.2)

    path = out / "shorts.jsonl"
    with open(path, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    missing = sum(1 for r in rows if not r["transcript"])
    print(f"\nWrote {len(rows)} Shorts → {path}")
    if not a.no_transcripts and missing:
        print(f"{missing} have no transcript; hooks for those come from the title only.")


if __name__ == "__main__":
    main()
