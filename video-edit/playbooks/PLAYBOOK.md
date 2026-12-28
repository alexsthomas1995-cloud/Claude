# RETIRED (17 Dec 2026)

This was an old copy of the street interview rules. Do NOT use it.

- Street interviews: `PLAYBOOK_interview.md`
- Talking heads: `PLAYBOOK_talking_head.md`

## Every video, before the review page (Alex, 28 Dec 2026)
- Pauses: run `tools/pausescan.py <no-music master>` (mouth motion on the picture + sound above 300 Hz). Every pause over about 0.6 s on screen is cut, kept with a stated reason (emotional beat, laugh, deliberate emphasis), or, if a cut would clip a word, listed on the review card with its time and why. In street interviews track the guest's face (Kel is off camera; allow for camera motion); in podcasts, whoever has the word. Give the fresh reviewer the scan table.
- Cut-off-word gate: quiet before/after a cut is measured above 300 Hz on every video (Alex, 28 Dec: "Low hum: every video"), threshold from the full-band floor. The word check (whole cut + 4 s edge re-listen) is unchanged.
- Colour: page copy and PREVIEW via `tools/pagecopy.py --auto` (runs `tools/colourcheck.py`; no card on a fail); HDR raws: `tools/hdrmeta.py copy-amve` onto the master; photos into HLG via `hdrlib.IMG2HLG_VF`. Long videos (podcasts) get a low-bit page copy with a LOW-BITS warning: judge colour from the master, not that copy.
- Posting (research only, untested, nothing posted): YouTube accepts HLG and makes its own SDR. Instagram/TikTok via API (Metricool) have no documented HDR handling; TikTok is reported to handle HDR badly. Plan until tested: HLG master (with amve) for YouTube and Instagram, an SDR Rec.709 deliverable for TikTok. A private test post per platform is Alex's call.

