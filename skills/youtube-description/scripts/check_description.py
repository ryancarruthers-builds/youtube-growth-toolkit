#!/usr/bin/env python3
"""Check a youtube-description.md against YouTube's rules and the channel's conventions.

Usage: check_description.py youtube-description.md [--duration SECONDS]
           [--domain example.com --tracking "utm_source=youtube&utm_medium=video"] [--no-links]

Checks the "## Description (copy from here)" section (or the whole file if that heading is missing):
  - 5,000 character limit, no < or > (YouTube rejects them)
  - chapters: first is 0:00, at least 3, ascending, each >= 10s, inside --duration
  - hashtags: 1-3 at the end (more than 15 anywhere and YouTube ignores them all)
  - every link to --domain carries the --tracking parameters
  - every URL returns HTTP 200 (skip with --no-links)
Exits 1 if anything fails.
"""
import argparse
import re
import sys
import urllib.request

LIMIT = 5000


def section(text, heading):
    m = re.search(rf"^## {re.escape(heading)}.*?$\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else None


def to_seconds(ts):
    parts = [int(p) for p in ts.split(":")]
    s = 0
    for p in parts:
        s = s * 60 + p
    return s


def url_status(url):
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "Mozilla/5.0 (compatible; youtube-growth-toolkit)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # DNS, timeout, TLS
        return f"error: {e.__class__.__name__}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--duration", type=float, help="length of the final cut in seconds")
    ap.add_argument("--domain", help="your site; links to it must carry --tracking")
    ap.add_argument("--tracking", help="query string every link to --domain must contain")
    ap.add_argument("--no-links", action="store_true", help="skip the HTTP checks")
    args = ap.parse_args()

    text = open(args.path, encoding="utf-8").read()
    desc = section(text, "Description (copy from here)")
    if desc is None:
        print("WARN  no '## Description (copy from here)' heading; checking the whole file")
        desc = text

    fails = []

    n = len(desc)
    print(f"{'OK  ' if n <= LIMIT else 'FAIL'}  length {n}/{LIMIT} characters")
    if n > LIMIT:
        fails.append("over 5,000 characters")

    brackets = [c for c in desc if c in "<>"]
    if brackets:
        fails.append("contains < or >")
        print(f"FAIL  {len(brackets)} angle bracket(s); YouTube rejects descriptions with < or >")
    else:
        print("OK    no angle brackets")

    chapters = re.findall(r"^((?:\d+:)?\d{1,2}:\d{2})\s+\S", desc, re.M)
    secs = [to_seconds(c) for c in chapters]
    problems = []
    if len(secs) < 3:
        problems.append(f"only {len(secs)} chapter(s), need 3+")
    if secs and secs[0] != 0:
        problems.append("first chapter isn't 0:00")
    for a, b, ca, cb in zip(secs, secs[1:], chapters, chapters[1:]):
        if b <= a:
            problems.append(f"{cb} doesn't come after {ca}")
        elif b - a < 10:
            problems.append(f"{ca} -> {cb} is under 10s")
    if args.duration and secs:
        if secs[-1] >= args.duration:
            problems.append(f"last chapter {chapters[-1]} is past the {args.duration:.0f}s video")
        elif args.duration - secs[-1] < 10:
            problems.append(f"last chapter {chapters[-1]} is under 10s before the end")
    if problems:
        fails.append("chapters")
        for p in problems:
            print(f"FAIL  chapters: {p}")
    else:
        print(f"OK    {len(secs)} chapters ({', '.join(chapters)})")
    if not args.duration:
        print("WARN  no --duration given; can't check the last chapter against the video length")

    tags = re.findall(r"(?<![\w&])#[A-Za-z][\w]*", desc)
    last_line = desc.strip().splitlines()[-1] if desc.strip() else ""
    end_tags = re.findall(r"#[A-Za-z]\w*", last_line)
    if len(tags) > 15:
        fails.append("hashtags")
        print(f"FAIL  {len(tags)} hashtags; over 15 and YouTube ignores all of them")
    elif not end_tags:
        print("WARN  no hashtags on the last line (the format ends with three)")
    elif len(end_tags) != 3:
        print(f"WARN  {len(end_tags)} hashtags on the last line; the format uses exactly 3")
    else:
        print(f"OK    hashtags {' '.join(end_tags)}")

    urls = sorted(set(u.rstrip(".,)") for u in re.findall(r"https?://\S+", desc)))
    if args.domain and args.tracking:
        missing = [u for u in urls if args.domain in u and args.tracking not in u]
        if missing:
            fails.append("tracking")
            for u in missing:
                print(f"FAIL  missing tracking parameters: {u}")
        else:
            print(f"OK    tracking on every {args.domain} link")
    else:
        print("WARN  no --domain/--tracking given; link tracking not checked")

    if not args.no_links:
        for u in urls:
            st = url_status(u)
            ok = st == 200
            print(f"{'OK  ' if ok else 'FAIL'}  {st}  {u}")
            if not ok:
                fails.append(f"link {u}")

    placeholders = re.findall(r"\[(?:link|LINK|TODO|TBD)[^\]]*\]", desc)
    if placeholders:
        print(f"WARN  unfilled placeholders: {', '.join(sorted(set(placeholders)))}")

    print()
    if fails:
        print(f"FAILED: {', '.join(fails)}")
        sys.exit(1)
    print("PASSED")


if __name__ == "__main__":
    main()
