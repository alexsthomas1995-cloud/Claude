# edit_notes — IMG_6032 "What's the hardest thing you have overcome?"

**Source:** Drive `IMG_6032.MOV` (iPhone, 1080×1920 after rotation, 30 fps, Rec.709 SDR — checked stream metadata + frames; no HLG).
**Output:** `IMG_6032_cut_v2.mp4` — 1080×1920, 30 fps, 80.37 s, 2411 frames. `_phone.mp4` = smaller review encode of the same cut.

## Hook
**Natural opening.** Alex's full question → straight into the guest's answer on real words ("The hardest thing that I overcome was…"). Cut: "You ready? / Yeah", guest repeating "Overcome?", Alex's clarifier "In life? Anything? Relationships…", the 6 s blank thinking pause, and "Well, I mean" (filler). First frame is the guest's face; Alex caption from frame 0. No pulled line beat the natural opening (the "brother disappeared" line needs the Mexico/security setup).

## Beats (output times)
- **Setup** 2.0 s — family back in Mexico, security wasn't the best.
- **Low point** 12.2 s — "My, my brother like disappeared for like two days… expecting the worst" → 23.9 s "the worst two days of all my life"; 28.8–54.7 s the night: nightclub → not in his room → location not popping up → called best friend → "No, I don't know…".
- **Turn** 54.7 s — "And that's the moment that actually I panicked" → searching with mother and father → 64.7 s "after a day, like we found him, thankfully. Two days."
- **Payoff** 69.6 s — "So it's actually fine?" / "like nothing happened" / "he's actually right now in Portugal… he's going for a nightclub." Ends on his smile, ~1.0 s hold (79.4 s).
- Turn at ~68% of runtime (story structure: guest reveals he was found early, then tells the night in detail).

## Cut list (source → output)
| # | Source s | Output s | Content |
|---|---|---|---|
| 1 | 2.467–4.500 | 0.00–2.03 | Alex question |
| 2 | 17.500–27.633 | 2.03–12.17 | "The hardest thing… in my country." |
| 3 | 35.633–47.400 | 12.17–23.93 | "My, my brother… best possible way." |
| 4 | 47.700–52.533 | 23.93–28.77 | "But yeah, I think… of all my life." |
| 5 | 66.533–72.467 | 28.77–34.70 | "He went out… my location with him" |
| 6 | 80.367–95.867 | 34.70–50.20 | "when I woke up… 'No, I…'" |
| 7 | 96.267–100.767 | 50.20–54.70 | "I, I, I don't know thing about me, like in 3 a.m." |
| 8 | 101.067–111.067 | 54.70–64.70 | "And that's the moment… searching everywhere." |
| 9 | 111.400–127.067 | 64.70–80.37 | "And after a day…" → "…for a nightclub." + hold |

**Removed:** the "You mean financially? / What? / No… because of violence" mix-up (confusing; "security" already carries it), "and thankfully we were able to find him" (repeat), Alex's long follow-up setup, "and vice versa because we don't want my parents to have our location, but at some point like" (tangent), 0.4 s stutter pause, "Gotcha / what's your name" outro.

**Cut-edge check (after 30 fps frame snapping):** every OUT ≥150 ms after last sound on the voice track (187–367 ms; fricative/breath energy counted via DF3 envelope incl. >3 kHz band); every IN before the next word onset. No gain dips used anywhere.

## Emotional moments
- Kept: "expecting the worst", "the worst two days of all my life", "that's the moment that actually I panicked", Alex's "Wow." reaction, the guest's smile/laugh through the payoff, 1 s hold on the smile.
- Cut: none of the strong ones. The 6 s pre-answer pause was a blank thinking pause (no visible reaction) → trimmed.

## Unclear words & rulings (Whisper medium.en + large-v3, wav2vec2 CTC on raw and DF3, plus CTC forced-alignment scoring of alternatives)
| Line | Evidence | Ruling |
|---|---|---|
| "expecting the worst" | medium/CTC-raw: worst; large: words; CTC-DF3: wars | **worst** |
| friend: "I don't know thing about me, like in 3 a.m." | both Whispers same; CTC scoring strongly prefers "thing about me like in" over "nothing about him (like) since" (−51 vs −97 raw) | verbatim broken English, **kept** (evidence not split) |
| Alex: "So it's actually fine?" | large + CTC both raw/DF3 prefer "it's" over "he's" | **it's** |
| guest: "like nothing happened" | Whispers: "like nothing like nothing happened"; CTC scoring prefers single "like nothing happened" (both stems) | **"Yeah, yeah, like nothing happened."** (harmless) |
| Alex: "In Portugal?" | Whispers: Portugal; CTC scoring: "in portugal" beats "in another country" on both stems | **In Portugal?** |
| guest: "he's going for a nightclub" | Whispers: "it's going for a nightclub"; CTC-DF3 best "he's going for a", raw best "he's going to a" | **he's going for a nightclub** (harmless) |
| "that security" | large/CTC hear a filler "is/i" before security | filler not captioned |
| Speaker attribution | by mouth movement on frames (pitch/level don't separate) | Alex: "Wow. So it's actually fine?", "In Portugal?"; guest: the rest |

## Look & sound
- Colour: Rec.709 pass-through, no LUT, no grade.
- Captions: Arimo Bold, ASS 88 (79–85 on 4 lines that would otherwise exceed the 840 px safe width), sentence case, no outline/box, soft shadow (slightly denser than "faint" so white text reads on the white shirt stripes — flag if too heavy). Alex #FAFA3A at y≈1080, guest #FFFFFF at y≈1320; never over the face; no caption spans a cut.
- Overlays: "THE CONNECTION LAB" wordmark top-left all video (**text placeholder — real logo asset not available here**); CTA bubble "This question came from our card game." at 7.0 s, fully readable 3.2 s (**placeholder styling**). No card visible in shot → no pointer. No location tag. Zoom 1.0 except a slow 1.00→1.06 push on the final lines (from 74.7 s).
- Audio: guest = DeepFilterNet3 blended 80/20 with raw, 90 Hz HP, no 3 kHz boost. Alex = raw + 90 Hz HP, set 1.5 dB under guest (−2.4 dB trim). No music (none chosen; optional per playbook) → no 14-day bed check needed.
- Master: 2-stage gentle compression + oversampled limiter, linear gain → **−14.0 LUFS integrated, −3.1 dBTP** (ffmpeg ebur128 on final mp4).

## Self-check results
- Frame count 2411 = sum of segments; A/V durations match (80.366 s); seek accuracy verified frame-exact on 3 segments.
- Pause click scan (HF >4 kHz peak vs local median, flag ≥ −27 dBFS in pauses) on dialog stem and final mix: **0 hits**. Joins: max +6.5 dB HF vs local median (no click shape).
- Filler in first 3 s: none. Question lands at 0 s.
- Captions checked against audio word-by-word (rulings above).

## Not done (outside this session's scope)
- No LEDGER / Content Tracker / Metricool checks or booking. No spacing checks.
- Real wordmark/CTA assets needed for final.

## Post copy draft
- Line 1: What's the hardest thing you have overcome?
- Line 2: "I think that was the worst two days of all my life."
- Line 3: Send this to someone you'd search the whole city for.
- Hashtags: #streetinterview #family #mexico #deepquestions #theconnectionlab
- YouTube title: My brother disappeared for two days
