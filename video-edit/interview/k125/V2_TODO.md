# Kel 12-5 — v2 to-do (self-review 17 Dec failed all six v1 cuts)
Blocked: Drive download quota exceeded on all 12-5 raws (incl. temp copies) since ~08:50 UTC 17 Dec. Retry later.
Specs in this folder already have tails extended (tools/fixtail.py) and music_db -22.

All cuts:
- Drop the card-game bubble (cta null), per 17 Dec playbook.
- New question style: BIG centred text, 1–2 words at a time (PLAYBOOK_interview 17 Dec section).
- Answer captions baseline y 1300–1400 (now ~1280).
- chk tail >= 150 ms at every out; no hard cut inside continuous speech.

Per cut (times = v1 output):
- 0504: "I, uh" at 0:02.3 (start later); "million pieces" clipped 0:50.3; tails 0:23.1/0:37.0/0:46.3; "I feel, I feel" at 1:08.4 (caption both or cut the first); note: "very positively" gives the payoff early.
- 0505: hard cuts 0:22.6/0:28.6/0:35.3/0:38.4/0:56.7; uncaptioned "that" 0:22.6; check "and the way I've reached" vs "and where".
- 0506: open on "I think we were…" (drop "And no"); "Yes," uncaptioned 0:05.4; tails 0:10.0/0:19.4/0:23.7/0:29.0; 0:34.4 continuous across cut.
- 0507: drop "Yeah," + "uh" (0:03.5–0:04.7); hard cuts 0:03.6/0:04.7/0:15.2/0:23.8/0:31.3/0:38.1.
- 0508: drop opening "And"; tails 0:11.6/0:32.4/0:43.96/0:46.3/0:53.3; consider ending on the "pure being… conflict" line.
- 0509: open on "I know myself better…" or "My partner is a mirror"; hard cuts 0:07.5/0:17.2/0:18.0/0:23.5/0:34.3/0:43.7/0:51.0; 0:47.0 "someone else, it will" splice wrong.

Naming (17 Dec): put the DJI source name in every cut name, e.g. "DJI_20261207132226_0004_D cut v2.mp4" (+ PREVIEW/txt same base).
0004 DJI_20261207132226_0004_D, 0005 DJI_20261207132927_0005_D, 0006 DJI_20261207134437_0006_D,
0007 DJI_20261207145910_0007_D, 0008 DJI_20261207150435_0008_D, 0009 DJI_20261207153902_0009_D.
Alex on 0004 (17 Dec): remove "uh" at 0:04, fix cutoff at ~0:50 ("million pieces"), remove card-game bubble.
Before rendering: git pull; re-read HANDOFF.md (Usage rules) + PLAYBOOK_interview.md; read queued notifications.
