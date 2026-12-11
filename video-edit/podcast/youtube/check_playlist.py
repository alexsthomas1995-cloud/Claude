#!/usr/bin/env python3
"""Confirm podcast episodes reached the YouTube podcast playlist (Make adds them every 2 h).
Read-only: fetches public Atom feeds, changes nothing on YouTube.
Usage: check_playlist.py <video_id> [...]   # check these IDs
       check_playlist.py                     # check every recent channel upload whose description has #ConnectionLabPodcast
Exit 0 = all present, 1 = something missing, 2 = feed error.
Run about 4 h after an episode goes public on YouTube.
"""
import sys, urllib.request, xml.etree.ElementTree as E
PLAYLIST = "PLXOFAM7n_237zLkOU_weUS-Sy2scgujBT"; CHANNEL = "UCQNlK--gIre15n6ciemFBHQ"; TAG = "#ConnectionLabPodcast"
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}

def feed(q):
    url = "https://www.youtube.com/feeds/videos.xml?" + q
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
            root = E.fromstring(r.read())
    except Exception as e:
        print(f"FEED ERROR reading {url}: {e}"); sys.exit(2)
    return [(e.find("yt:videoId", NS).text, e.find("a:title", NS).text, e.find("a:published", NS).text,
             (e.find("m:group/m:description", NS).text or "")) for e in root.findall("a:entry", NS)]

pl = feed("playlist_id=" + PLAYLIST); have = {v for v, *_ in pl}
print(f"playlist has {len(pl)} video(s): " + ", ".join(f"{v} ({t})" for v, t, *_ in pl))
if sys.argv[1:]:
    want = [(v, "") for v in sys.argv[1:]]
else:
    want = [(v, t) for v, t, p, d in feed("channel_id=" + CHANNEL) if TAG in d]
    print(f"recent channel uploads tagged {TAG}: {len(want)}")
    if not want:
        print(f"NO RECENT UPLOAD HAS {TAG} in its description, so Make has nothing to add. "
              f"Check the episode's description, or pass its video ID."); sys.exit(1)
missing = [(v, t) for v, t in want if v not in have]
for v, t in want: print(("  ok      " if v in have else "  MISSING ") + v + (f"  {t}" if t else ""))
if missing:
    print(f"\nNOT IN PLAYLIST: {', '.join(v for v, _ in missing)}. Make's YouTube step may have failed "
          f"(or its description lacks {TAG} on line 1). Check the Make scenario's run history, "
          f"or add it to the playlist by hand.")
    sys.exit(1)
print("all in playlist")
