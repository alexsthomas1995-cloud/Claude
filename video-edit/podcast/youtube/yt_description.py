#!/usr/bin/env python3
"""Build a podcast episode's YouTube description. First line is always #ConnectionLabPodcast:
Make adds every video whose description contains that tag to the podcast playlist (every 2 h).
Only podcast episodes get the tag; never use this for other long videos.
Usage: yt_description.py <body.txt> [chapters.txt] > description.txt
       yt_description.py --check <description.txt>   # exit 1 unless line 1 is the tag
"""
import sys
TAG = "#ConnectionLabPodcast"
# Footer rule (Alex, 17 Dec): every podcast description tags both Instagram accounts
FOOTER = "Follow along: Instagram @connectionlabteam and @thisisalext"
OLD_FOOTER = "Follow along: Instagram @connectionlabteam"

def build(body, chapters=""):
    lines = [l for l in body.strip().splitlines() if l.strip() != TAG]   # no duplicate tag
    lines = [FOOTER if l.strip() == OLD_FOOTER else l for l in lines]
    out = [TAG, ""] + lines
    if chapters.strip(): out += ["", "Chapters:"] + chapters.strip().splitlines()
    if not any(FOOTER in l for l in out): out += ["", FOOTER]
    d = "\n".join(out).rstrip() + "\n"
    if len(d) > 5000: sys.exit(f"description is {len(d)} chars; YouTube allows 5000")
    if "<" in d or ">" in d: sys.exit("YouTube rejects < or > in descriptions")
    return d

def ok(d): return d.lstrip("﻿").splitlines()[:1] == [TAG]

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--check"]:
        good = ok(open(a[1], encoding="utf-8").read())
        print("ok: starts with " + TAG if good else "MISSING: line 1 must be " + TAG + " or Make won't add it to the playlist")
        sys.exit(0 if good else 1)
    if not a: sys.exit(__doc__)
    sys.stdout.write(build(open(a[0], encoding="utf-8").read(), open(a[1], encoding="utf-8").read() if len(a) > 1 else ""))
