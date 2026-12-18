#!/usr/bin/env python3
"""
Turn shorts.jsonl into the numbers for a Shorts performance report. Standard library only.

    python3 -I shorts_stats.py shorts/@handle/shorts.jsonl [--min-age 7] [--out shorts/@handle/]

Writes <out>/STATS.md and <out>/stats.json. The ranking metric is views per day since upload,
capped at 90 days, so a two-week-old Short isn't ranked against one that's been up a year.
Shorts younger than --min-age days are listed but left out of the comparisons.
"""
import argparse
import json
import re
import statistics as st
from pathlib import Path

HOOK_WORDS = 25


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def score(r):
    days = max(1, min(r["age_days"] or 1, 90))
    return r["views"] / days


def hook(r):
    words = r.get("transcript", "").split()
    return " ".join(words[:HOOK_WORDS]) + ("…" if len(words) > HOOK_WORDS else "")


def first_sentence(r):
    t = r.get("transcript", "")
    m = re.match(r"(.{10,220}?[.?!])(\s|$)", t)
    return (m.group(1) if m else t[:160]).strip()


def title_features(t):
    words = t.split()
    return {
        "question": t.strip().endswith("?"),
        "number": bool(re.search(r"\d", t)),
        "starts_why_how_what_when": bool(re.match(r"(?i)(why|how|what|when|the real reason)\b", t)),
        "first_person": bool(re.search(r"(?i)\b(i|i'm|my|we|our)\b", t)),
        "names_a_person_or_brand": sum(1 for w in words[1:] if w[:1].isupper()) >= 2,
        "chars": len(t),
    }


def med(xs):
    return st.median(xs) if xs else 0


def fmt(n):
    if isinstance(n, float) and not n.is_integer() and abs(n) < 100:
        return f"{n:.1f}"
    return f"{n:,.0f}"


def group_summary(rows):
    feats = [title_features(r["title"]) for r in rows]
    n = len(rows) or 1
    likes = [r["likes"] / r["views"] * 100 for r in rows if r["views"]]
    words = [len(r["transcript"].split()) for r in rows if r.get("transcript")]
    return {
        "count": len(rows),
        "median_views": med([r["views"] for r in rows]),
        "median_views_per_day": med([score(r) for r in rows]),
        "median_duration_s": med([r["duration"] for r in rows]),
        "median_words": med(words),
        "median_like_rate_pct": round(med(likes), 2),
        "median_title_chars": med([f["chars"] for f in feats]),
        "share_question_titles": round(sum(f["question"] for f in feats) / n * 100),
        "share_number_titles": round(sum(f["number"] for f in feats) / n * 100),
        "share_why_how_titles": round(sum(f["starts_why_how_what_when"] for f in feats) / n * 100),
        "share_first_person_titles": round(sum(f["first_person"] for f in feats) / n * 100),
        "share_named_entity_titles": round(sum(f["names_a_person_or_brand"] for f in feats) / n * 100),
    }


def duration_buckets(rows):
    edges = [(0, 30), (30, 45), (45, 60), (60, 90), (90, 120), (120, 181)]
    out = []
    for lo, hi in edges:
        b = [r for r in rows if lo <= r["duration"] < hi]
        if b:
            out.append((f"{lo}–{hi - 1}s", len(b), med([score(r) for r in b])))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("jsonl")
    ap.add_argument("--min-age", type=int, default=7)
    ap.add_argument("--out")
    a = ap.parse_args()

    out = Path(a.out or Path(a.jsonl).parent)
    rows = load(a.jsonl)
    young = [r for r in rows if r["age_days"] is not None and r["age_days"] < a.min_age]
    rows = [r for r in rows if r not in young]
    rows.sort(key=score, reverse=True)
    n = len(rows)
    if n < 10:
        print(f"Only {n} Shorts old enough to compare. The patterns below are anecdotes, not evidence.")
    q = max(1, n // 5)
    top, bottom, middle = rows[:q], rows[-q:], rows[q:-q] if n > 2 * q else []

    views = [r["views"] for r in rows]
    total = sum(views)
    top_share = sum(r["views"] for r in top) / total * 100 if total else 0
    gs = {"top": group_summary(top), "middle": group_summary(middle), "bottom": group_summary(bottom)}

    L = []
    L.append(f"# Shorts stats: {n} Shorts compared")
    if young:
        L.append(f"\n{len(young)} Shorts under {a.min_age} days old were left out of the comparisons.")
    dates = sorted(r["upload_date"] for r in rows if r["upload_date"])
    if dates:
        L.append(f"\nUploaded {dates[0]} to {dates[-1]}. Total views {fmt(total)}, median {fmt(med(views))}, "
                 f"mean {fmt(st.mean(views)) if views else 0}.")
    L.append(f"\n**Concentration:** the top 20% ({q} Shorts) earned {top_share:.0f}% of all views. "
             "Above ~70% means the channel lives on breakouts, so study the breakouts, not the averages.")

    L.append("\n## Top 20% vs middle vs bottom 20% (ranked by views per day, first 90 days)\n")
    keys = [("count", "Shorts"), ("median_views", "Median views"), ("median_views_per_day", "Median views/day"),
            ("median_duration_s", "Median length (s)"), ("median_words", "Median words spoken"),
            ("median_like_rate_pct", "Median like rate (%)"), ("median_title_chars", "Median title length (chars)"),
            ("share_question_titles", "Titles that are questions (%)"),
            ("share_number_titles", "Titles with a number (%)"),
            ("share_why_how_titles", "Titles starting why/how/what/when (%)"),
            ("share_first_person_titles", "First-person titles (%)"),
            ("share_named_entity_titles", "Titles with 2+ capitalised words after the first (%)")]
    L.append("| | Top 20% | Middle | Bottom 20% |\n|---|---:|---:|---:|")
    for k, label in keys:
        L.append(f"| {label} | " + " | ".join(fmt(gs[g][k]) for g in ("top", "middle", "bottom")) + " |")

    L.append("\n## Length\n\n| Length | Shorts | Median views/day |\n|---|---:|---:|")
    for label, c, m in duration_buckets(rows):
        L.append(f"| {label} | {c} | {fmt(m)} |")

    def table(title, rs):
        L.append(f"\n## {title}\n")
        L.append("| # | Title | Views | Views/day | Length | Like rate | Uploaded |\n|---:|---|---:|---:|---:|---:|---|")
        for i, r in enumerate(rs, 1):
            lr = f"{r['likes'] / r['views'] * 100:.1f}%" if r["views"] else "–"
            L.append(f"| {i} | [{r['title']}]({r['url']}) | {fmt(r['views'])} | {fmt(score(r))} | {r['duration']}s | {lr} | {r['upload_date']} |")

    table("Top 20%", top)
    table("Bottom 20%", bottom)

    L.append("\n## Hooks: the first sentence of each top-20% Short\n")
    for r in top:
        L.append(f"- **{r['title']}**: {first_sentence(r) or '(no transcript)'}")
    L.append("\n## Hooks: the first sentence of each bottom-20% Short\n")
    for r in bottom:
        L.append(f"- **{r['title']}**: {first_sentence(r) or '(no transcript)'}")

    if young:
        L.append("\n## Too new to rank\n")
        for r in young:
            L.append(f"- {r['title']} ({r['age_days']} days, {fmt(r['views'])} views)")

    out.mkdir(parents=True, exist_ok=True)
    (out / "STATS.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    json.dump({"groups": gs, "top_share_pct": round(top_share, 1),
               "top": [r["id"] for r in top], "bottom": [r["id"] for r in bottom],
               "hooks": {r["id"]: hook(r) for r in rows}},
              open(out / "stats.json", "w", encoding="utf-8"), indent=2)
    print(f"{n} Shorts compared. Top 20% = {top_share:.0f}% of views. → {out / 'STATS.md'}")


if __name__ == "__main__":
    main()
