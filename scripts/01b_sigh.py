"""Breathy, tired (unvoiced) sigh takes -> voices/sigh_take<n>.mp3"""
from concurrent.futures import ThreadPoolExecutor
from eleven import sfx, ROOT
P = ["A sad tired man exhales one long weary sigh of disappointment, breath only, no voice, close mic",
     "One slow defeated nasal exhale, bored exhausted man letting out a long breath, quiet room",
     "Long deflated sigh, like air slowly leaving a balloon, sad comedic man, breath only"]
def j(i): sfx(P[i], ROOT/f"voices/sigh_take{i+1}.mp3", 2.2, 0.7)
with ThreadPoolExecutor(2) as p: list(p.map(j, range(3)))
