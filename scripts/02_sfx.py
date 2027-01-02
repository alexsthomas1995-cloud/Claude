"""Sound effects and music -> assets/audio/"""
from concurrent.futures import ThreadPoolExecutor
from eleven import sfx, post, ROOT
A = ROOT/"assets/audio"
SFX = {
 "poof": ("cartoon magic puff of smoke pop, short, comedic", 1.0),
 "pop": ("single cartoon bubble pop, dry, short", 0.5),
 "whoosh": ("fast cartoon whoosh swish, short", 0.6),
 "swipe": ("quick light paper swipe swish, very short", 0.5),
 "scratch": ("vinyl record scratch stop, short, comedic", 0.8),
 "sparkle": ("dreamy harp glissando sparkle, light, cartoon daydream", 1.5),
 "toss": ("crumpled paper ball thrown, light paper rustle", 0.7),
 "bin": ("crumpled paper ball landing softly in a full wastebasket, light rustle thud", 0.8),
 "covers": ("bed blanket pulled up, soft fabric rustle", 1.0),
 "room": ("very quiet bedroom at night room tone, faint distant crickets", 9.0),
 "buzz": ("phone vibrating on silent, two short buzzes, close", 0.8),
 "heart": ("slow suspenseful heartbeat, deep, clean, tense", 3.4),
 "roll": ("quiet suspense snare drum roll building up in intensity, no cymbal at end", 3.4),
 "chime": ("soft angelic harp and bell chime, short, warm, comedic", 1.5),
 "slurp": ("short polite coffee sip slurp, cartoon", 0.6),
 "flip": ("smartphone placed face down on blanket covered table, soft thunk", 0.5),
 "boing": ("small cartoon spring boing, short, light", 0.6),
 "crowd": ("group of paper puppets turning at once, creaky cartoon turn", 1.2),
}
MUSIC = {
 "m_park": ("Light goofy instrumental comedy music, ukulele, whistling, plucky tuba, glockenspiel, sunny park, 120 bpm, starts immediately, no vocals", 12000),
 "m_devil": ("Sneaky mischievous instrumental comedy music, pizzicato strings, bass clarinet, finger snaps, muted trumpet, tiptoe groove, 115 bpm, starts immediately, no vocals", 20000),
 "m_angel": ("Warm gentle comedic instrumental, soft harp, ukulele, glockenspiel, hopeful, light, starts immediately, no vocals", 14000),
 "m_end": ("Short gentle hopeful ukulele and glockenspiel outro, warm, instrumental, starts immediately, resolves", 6000),
}
def s(k): sfx(SFX[k][0], A/f"{k}.mp3", SFX[k][1])
def m(k): (A/f"{k}.mp3").write_bytes(post("/v1/music?output_format=mp3_44100_128", {"prompt": MUSIC[k][0], "music_length_ms": MUSIC[k][1]}))
if __name__ == "__main__":
    A.mkdir(parents=True, exist_ok=True)
    def run(j):
        try: j[0](j[1])
        except Exception as e: print(j[1], e)
    with ThreadPoolExecutor(3) as p: list(p.map(run, [(s, k) for k in SFX] + [(m, k) for k in MUSIC]))
