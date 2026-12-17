# Edit notes: 11-21 Alex 2: how-to-change-in-a-moment_v1 (2nd editor, 2026-12-17)

**Source:** Drive 11-21 - Pain / `Alex 2.mp4` (id 1oNvUZYbXLxJy8wyjZPbAVaoUujVBqrh6). 42:11 Q&A with Kelvin, 1080x1920 HEVC 10-bit 50 fps, Rec.709. One camera, RØDE on both channels (dual-mono). No earlier cut in Claude edits came from it.
Only bytes 0–1.2 GB plus the moov tail were downloaded (Drive quota). Rebuilt as a sparse file, so the first ~13:10 is usable. Clip = source 3:11.7–5:10.
**Rebuild:** workdir with `a2.mp4` (source) and `words2.json` (= `flow/words/words2_alex2.json`), cfg `flow/cfg/a2.json` (rnn = GregorR rnnoise-models bd.rnnn; fix the path),
`render_short.py . a2.json`, then music m4 with add_music.py using the music loudnorm at I=-27 (+3 dB over the default, fresh-eyes note), then +0.9 dB → −14.0 LUFS / −2.7 dBTP.
New render_short cfg flags: `cap_clamp_seg` (a caption never runs past its segment's cut) and `cap_no_orphan` (no one-word captions).

## Story
Hook = natural line "Tony Robbins actually has a really amazing technique called leveraging" (first word on frame 1). Then the claim (decisions happen in an instant), the alcoholic example, the leveraging definition, the junk-food method (list the pain; 1 / 5 / 10 / 25 years / deathbed), the climax ("you've had enough"), and the payoff "bring it forward so that you can make that decision now".
Cut: "it didn't take 10 years…" repeats, "so basically how it works is…", "you list that", "the whole goal of this is…" repeat (267.7–283.1), "that's this leveraging technique".
Kept (no pause to cut in, fluent speech): "you know" ×3, "all these things, all these like", "You're probably, your body's", "you just want, you just have", "There's, there's".

## Cuts (orig s): all OUT ≥150 ms after the last sound (denoised envelope, −45 dB), all INs before the next word
191.74–208.63 | 216.45–224.30 | 227.95–231.02 | 231.33–240.52 | 240.70–251.38 | 254.30–267.55 | 283.12–298.75 | 300.95–309.95 → 85.56 s
Framing: 1.8/1.6 crop alternating on each new thought, 1.95 punch on the climax, slow pushes on the 1-to-25-years build and on the payoff. Holds: 16.9 s and 15.6 s are kept on purpose (no mid-sentence switches).

## Captions and rulings
Clean serif CAPC (a3v7), 7 words / 34 chars. Rulings from isolated large-v3 re-transcriptions: "until your deathbed" (not "onto"); no "you know" before "a year from now"; "gonna" where spoken (37–53 s); "So instead"; single "thought" and "in a moment" (whisper dup tokens dropped).
Headline box "How to Change in a Single Moment" (Alex can change it): white rounded box, Source Serif 4 SemiBold 58, centre (540, 1110), whole video.

## Self-review
- Fresh-eyes reviewer pass 1 found: "onto"→"until", long captions, two mid-sentence switches, the OUT before "So instead" close to a sound, music low, orphan captions. All fixed. Pass 2 (fixes only) is clean apart from the notes below.
- Open, for Alex: first frame has downcast eyes (the first word lands on frame 1; the poster uses the warm frame at 16.8 s). A possible tiny fragment/click at 16.63 s, 220 ms before a cut (timing passes). The 1.6/1.8 framing step may read as a jump cut (same as the approved a3v7).
- −14.0 LUFS, −2.7 dBTP, no black or frozen frames, no caption spans a cut.

## More clips in Alex 2 (not cut yet)
In the downloaded part: comfort zone / resistance (6:34–7:17), personal story about surrendering into a relationship (7:17–9:50, don't name the partner), advice for people afraid of pain (12:34–…, continues past the downloaded part). The remaining ~29 min still needs to be downloaded once the Drive quota resets.
