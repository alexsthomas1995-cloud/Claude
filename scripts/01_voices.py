"""3 takes of every line -> voices/<line>_take<n>.mp3 + .json timestamps."""
import sys
from concurrent.futures import ThreadPoolExecutor
from eleven import tts, ROOT
GUY, DEVIL, ANGEL = "TX3LPaxmHKxFdv7VOQHJ", "N2lVS1w4EtoT3dr4eOWO", "cgSgspJ2msm6clMCkdW9"   # Liam, Callum, Jessica
# line id: voice, [direction per take], text, speed
LINES = {
 "g1": (GUY,   ["[awestruck, quickly]", "[nervous, hushed excitement]", "[awkward, in awe]"], "Whoa. I should go talk to her.", 1.2),
 "d1": (DEVIL, ["[smug]", "[amused, sleazy salesman]", "[sarcastic]"], "And say what, exactly?", 1.15),
 "d2": (DEVIL, ["[smug]", "[mock concern]", "[sleazy, matter-of-fact]"], "She'll think you're a creep.", 1.15),
 "d3": (DEVIL, ["[excited, announcing to a crowd]", "[shouting gleefully]", "[loud, theatrical]"], "The WHOLE PARK will think you're a creep!", 1.15),
 "d4": (DEVIL, ["[fast-talking salesman pitch]", "[smug, charming car salesman]", "[sleazy, excited, selling hard]"], "Go home. Use your phone. Hundreds of beautiful women. Zero rejection. Your own bed.", 1.2),
 "g2": (GUY,   ["[nervous, hopeful]", "[shy, sincere]", "[hesitant, daydreaming]"], "But... maybe she'll like me?", 1.1),
 "d5": (DEVIL, ["[dismissive, chuckling]", "[deadpan]", "[patronizing, smug]"], "Don't be crazy. That's dangerous.", 1.15),
 "g3": (GUY,   ["[long, tired sigh]", "[sighs deeply]", "[exhales slowly, sad]"], "Hahhh...", 0.9),
 "a1": (ANGEL, ["[warm, gentle, matter-of-fact]", "[kind, a little tired]", "[deadpan, warm]"], "You don't have to live like this.", 1.1),
 "d7": (DEVIL, ["[panicking]", "[alarmed, talking fast]", "[desperate, pleading]"], "No, no, no. Don't listen to her!", 1.2),
 "a2": (ANGEL, ["[calm, confident]", "[warm, unbothered]", "[deadpan, encouraging]"], "Join the 30-day dopamine detox.", 1.1),
 "d8": (DEVIL, ["[horrified]", "[shrieking in panic]", "[outraged, whiny]"], "Thirty DAYS?! I'll starve!", 1.15),
 "a3": (ANGEL, ["[warm, smiling]", "[encouraging]", "[calm, knowing]"], "Comment the word... detox.", 1.05),
 "d6": (DEVIL, ["[whispers]", "[whispers, cheerful]", "[whispers, smug]"], "Same time tomorrow?", 1.0),
}
def job(a):
    k, i = a; v, dirs, text, sp = LINES[k]
    tts(v, f"{dirs[i]} {text}", ROOT/"voices"/f"{k}_take{i+1}", seed=100+i, speed=sp, stability=[0.5, 0.3, 0.4][i])
if __name__ == "__main__":
    with ThreadPoolExecutor(2) as p: list(p.map(job, [(k, i) for k in (sys.argv[1:] or LINES) for i in range(3)]))
