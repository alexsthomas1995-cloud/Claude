# make_cartoons.py <outdir> -- original flat cartoon b-roll (1080x1920, 25fps, 4 s): anger, calm, pause
import sys, os, math, random, subprocess
from PIL import Image, ImageDraw, ImageFilter
W, H, S, FPS, DUR = 1080, 1920, 2, 25, 4.0
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
INK = (40, 32, 48)
def lerp(a, b, t): return a + (b - a) * t
def lc(c1, c2, t): return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def grad(c1, c2):
    im = Image.new("RGB", (W * S, H * S)); d = ImageDraw.Draw(im)
    for y in range(0, H * S, 8): d.rectangle([0, y, W * S, y + 8], fill=lc(c1, c2, y / (H * S)))
    return im
def P(*v): return [x * S for x in v]
def ell(d, cx, cy, rx, ry, **k): d.ellipse(P(cx - rx, cy - ry, cx + rx, cy + ry), **k)
def character(d, cx, cy, skin, mood, t, sc=1.0, eyes="open", look=(0, 0)):
    lw = int(10 * S)
    # body
    d.rounded_rectangle(P(cx - 230 * sc, cy + 200 * sc, cx + 230 * sc, cy + 760 * sc), radius=int(200 * S * sc), fill=(74, 96, 150), outline=INK, width=lw)
    # head
    ell(d, cx, cy, 270 * sc, 260 * sc, fill=skin, outline=INK, width=lw)
    # cheeks
    blush = lc(skin, (255, 120, 120), 0.45)
    ell(d, cx - 160 * sc, cy + 70 * sc, 45 * sc, 28 * sc, fill=blush); ell(d, cx + 160 * sc, cy + 70 * sc, 45 * sc, 28 * sc, fill=blush)
    ex, ey = 95 * sc, -30 * sc
    for s in (-1, 1):
        x = cx + s * ex; y = cy + ey
        if eyes == "closed":
            d.arc(P(x - 42 * sc, y - 30 * sc, x + 42 * sc, y + 30 * sc), 200, 340, fill=INK, width=lw)
        else:
            ell(d, x, y, 38 * sc, 46 * sc, fill=(255, 255, 255), outline=INK, width=int(7 * S))
            ell(d, x + look[0] * 14 * sc, y + look[1] * 16 * sc, 18 * sc, 22 * sc, fill=INK)
        # brows: mood -1 angry .. +1 relaxed/raised
        if mood > 0.5:  # relaxed: soft raised arcs
            d.arc(P(x - 50 * sc, y - 115 * sc, x + 50 * sc, y - 65 * sc), 200, 340, fill=INK, width=int(11 * S))
        else:  # mood -1 angry (inner end low) .. 0 neutral flat
            yin = y - 84 * sc - 26 * sc * mood; yout = y - 92 * sc
            d.line(P(x - s * 50 * sc, yout, x - s * 0 * sc + s * 0, yout) if False else P(x + s * 50 * sc, yout, x - s * 48 * sc, yin), fill=INK, width=int(12 * S))
    return cx, cy + 120 * sc
def mouth(d, mx, my, kind, sc=1.0, p=0.0):
    lw = int(10 * S)
    if kind == "smile": d.arc(P(mx - 70 * sc, my - 50 * sc, mx + 70 * sc, my + 40 * sc), 20, 160, fill=INK, width=lw)
    elif kind == "flat": d.line(P(mx - 50 * sc, my, mx + 50 * sc, my), fill=INK, width=lw)
    elif kind == "grit":
        d.rounded_rectangle(P(mx - 80 * sc, my - 28 * sc, mx + 80 * sc, my + 28 * sc), radius=int(14 * S), fill=(255, 255, 255), outline=INK, width=lw)
        for i in range(-2, 3): d.line(P(mx + i * 30 * sc, my - 28 * sc, mx + i * 30 * sc, my + 28 * sc), fill=INK, width=int(6 * S))
    elif kind == "o": ell(d, mx, my, 26 * sc, 32 * sc, fill=INK)
def finish(im, path):
    im.resize((W, H), Image.LANCZOS).save(path, quality=92)
def render(name, fn):
    fd = os.path.join(OUT, name + "_f"); os.makedirs(fd, exist_ok=True)
    n = int(DUR * FPS)
    for i in range(n): finish(fn(i / FPS, i), os.path.join(fd, f"{i:04d}.jpg"))
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(fd, "%04d.jpg"),
                    "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", os.path.join(OUT, name + ".mp4")], check=True)
    for f in os.listdir(fd): os.remove(os.path.join(fd, f))
    os.rmdir(fd)

def anger(t, i):
    k = ease(t / 2.6)
    im = grad(lc((150, 190, 230), (255, 150, 110), k), lc((210, 225, 245), (255, 205, 160), k)); d = ImageDraw.Draw(im)
    jit = 9 * k * k
    cx = 540 + jit * math.sin(i * 2.3); cy = 760 + jit * math.cos(i * 3.1)
    skin = lc((255, 214, 140), (255, 105, 90), k)
    mx, my = character(d, cx, cy, skin, -k, t)
    mouth(d, mx, my, "grit" if k > 0.45 else "flat")
    # steam puffs
    if t > 1.2:
        for s in (-1, 1):
            for j in range(3):
                ph = ((t - 1.2) * 1.4 + j / 3) % 1
                r = 30 + 60 * ph; a = int(255 * (1 - ph))
                px = cx + s * (250 + 40 * ph); py = cy - 220 - 260 * ph
                puff = Image.new("RGBA", im.size, (0, 0, 0, 0)); pd = ImageDraw.Draw(puff)
                pd.ellipse(P(px - r, py - r, px + r, py + r), fill=(255, 255, 255, a))
                im.paste(puff, (0, 0), puff)
    # anger mark
    if k > 0.6:
        d = ImageDraw.Draw(im); ax, ay = cx + 200, cy - 210; r = 46
        for ang in (45, 135, 225, 315):
            a = math.radians(ang); d.line(P(ax + math.cos(a) * 12, ay + math.sin(a) * 12, ax + math.cos(a) * r, ay + math.sin(a) * r), fill=(210, 40, 40), width=int(14 * S))
    return im

def calm(t, i):
    im = grad((150, 215, 200), (235, 245, 230)); d = ImageDraw.Draw(im)
    cx, cy = 540, 760
    # ripples
    for j in range(4):
        ph = (t / 2.2 + j / 4) % 1; r = 300 + 520 * ph; a = int(120 * (1 - ph))
        ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, a), width=int(8 * S)); im.paste(ov, (0, 0), ov)
    d = ImageDraw.Draw(im)
    sc = 1 + 0.025 * math.sin(t * 2 * math.pi / 2.0)
    mx, my = character(d, cx, cy, (255, 214, 140), 0.8, t, sc=sc, eyes="closed")
    mouth(d, mx, my, "smile", sc)
    # floating sparkles
    rnd = random.Random(3)
    for j in range(10):
        x = rnd.uniform(120, 960); y0 = rnd.uniform(300, 1700); y = y0 - 60 * t - 20 * math.sin(t * 2 + j)
        r = rnd.uniform(8, 16)
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    return im

def pause(t, i):
    im = grad((120, 110, 190), (230, 200, 230)); d = ImageDraw.Draw(im)
    cx, cy = 540, 860
    k = ease((t - 0.6) / 0.5)
    mx, my = character(d, cx, cy, (255, 214, 140), 0.0, t, eyes="open", look=(0.4, -0.9) if k > 0 else (0, 0))
    mouth(d, mx, my, "o" if k < 0.5 else "flat")
    # pause button pops in above head
    if k > 0:
        s = 0.6 + 0.4 * k + 0.08 * math.sin(min(1, k) * math.pi)
        bx, by, r = 540, 330, 150 * s
        ell(d, bx, by, r, r, fill=(255, 255, 255), outline=INK, width=int(10 * S))
        for o in (-1, 1): d.rounded_rectangle(P(bx + o * 42 * s - 20 * s, by - 62 * s, bx + o * 42 * s + 20 * s, by + 62 * s), radius=int(8 * S), fill=INK)
    # orbiting dots slowing to a stop
    sp = max(0.0, 1 - t / 1.4)
    for j in range(8):
        ang = j * math.pi / 4 + (min(t, 1.4) - 0.7 * min(t, 1.4) ** 2 / 1.4) * 2.5
        x = cx + 420 * math.cos(ang); y = cy + 420 * math.sin(ang)
        ell(d, x, y, 16, 16, fill=(255, 255, 255))
    return im


def lashout(t, i):
    k = ease(t / 0.8)
    im = grad((255, 140, 110), (255, 210, 170)); d = ImageDraw.Draw(im)
    jit = 7 * k; cx = 470 + jit * math.sin(i * 2.7); cy = 900 + jit * math.cos(i * 3.3)
    mx, my = character(d, cx, cy, (255, 110, 95), -1, t)
    ell(d, mx, my + 10, 70, 55, fill=INK); ell(d, mx, my + 35, 40, 18, fill=(230, 90, 90))
    # jagged shout bubble
    pop = ease((t - 0.3) / 0.35)
    if pop > 0:
        bx, by, r = 760, 440, 200 * (0.7 + 0.3 * pop) * (1 + 0.04 * math.sin(t * 20))
        pts = []
        for j in range(24):
            a = j * math.pi / 12; rr = r * (1.0 if j % 2 == 0 else 0.72)
            pts += P(bx + rr * math.cos(a), by + rr * 0.8 * math.sin(a))
        d.polygon(pts, fill=(255, 255, 255), outline=INK, width=int(10 * S))
        for o, ch in ((-70, "!"), (0, "#"), (70, "!")):
            x = bx + o
            if ch == "!":
                d.rounded_rectangle(P(x - 14, by - 75, x + 14, by + 20), radius=int(10 * S), fill=(210, 40, 40)); ell(d, x, by + 55, 16, 16, fill=(210, 40, 40))
            else:
                for dx in (-18, 18): d.line(P(x + dx, by - 60, x + dx - 10, by + 60), fill=INK, width=int(12 * S))
                for dy in (-22, 22): d.line(P(x - 45, by + dy, x + 45, by + dy), fill=INK, width=int(12 * S))
    return im

def phone(t, i):
    im = grad((60, 64, 96), (120, 120, 160)); d = ImageDraw.Draw(im)
    cx, cy = 540, 760
    # glow from phone
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for j in range(6): r = 420 - j * 60; od.ellipse(P(540 - r, 1120 - r, 540 + r, 1120 + r), fill=(150, 210, 255, 18))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    mx, my = character(d, cx, cy, (230, 220, 200), 0.0, t, look=(0, 1))
    mouth(d, mx, my, "flat")
    # phone + hands
    px, py = 540, 1130
    d.rounded_rectangle(P(px - 95, py - 160, px + 95, py + 160), radius=int(28 * S), fill=INK)
    d.rounded_rectangle(P(px - 78, py - 140, px + 78, py + 140), radius=int(18 * S), fill=(190, 225, 255))
    off = (t * 240) % 90
    for j in range(5):
        y = py - 130 + j * 90 - off
        if py - 140 < y < py + 100: d.rounded_rectangle(P(px - 62, y, px + 62, y + 60), radius=int(10 * S), fill=(255, 255, 255))
    for s_ in (-1, 1): ell(d, px + s_ * 105, py + 60, 48, 48, fill=(230, 220, 200), outline=INK, width=int(8 * S))
    return im

def free(t, i):
    im = grad((255, 205, 120), (255, 240, 205)); d = ImageDraw.Draw(im)
    cx = 540; cy = 820 - 40 * ease(t / 1.2) + 10 * math.sin(t * 3)
    # sun rays
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for j in range(16):
        a = j * math.pi / 8 + t * 0.25
        od.polygon(P(cx, cy, cx + 1400 * math.cos(a - 0.08), cy + 1400 * math.sin(a - 0.08), cx + 1400 * math.cos(a + 0.08), cy + 1400 * math.sin(a + 0.08)), fill=(255, 255, 255, 60))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    # raised arms
    up = ease(t / 0.7)
    for s_ in (-1, 1):
        sx, sy = cx + s_ * 200, cy + 330
        hx, hy = cx + s_ * (260 + 60 * up), cy + 330 - 420 * up
        d.line(P(sx, sy, hx, hy), fill=INK, width=int(46 * S)); d.line(P(sx, sy, hx, hy), fill=(74, 96, 150), width=int(30 * S))
        ell(d, hx, hy, 42, 42, fill=(255, 214, 140), outline=INK, width=int(8 * S))
    mx, my = character(d, cx, cy, (255, 214, 140), 0.8, t, eyes="closed")
    ell(d, mx, my + 8, 60, 40, fill=INK); ell(d, mx, my + 25, 32, 14, fill=(230, 90, 90))
    rnd = random.Random(7)
    for j in range(14):
        x = rnd.uniform(100, 980); y = rnd.uniform(200, 1800) - 120 * t; r = rnd.uniform(8, 18)
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    return im

def knees(t, i):
    im = grad((175, 160, 210), (235, 225, 240)); d = ImageDraw.Draw(im)
    cx, cy = 540, 700
    # crossed legs (cushion)
    ell(d, cx, 1460, 420, 110, fill=(200, 120, 90), outline=INK, width=int(10 * S))
    d.rounded_rectangle(P(cx - 330, 1300, cx + 330, 1440), radius=int(70 * S), fill=(74, 96, 150), outline=INK, width=int(10 * S))
    mx, my = character(d, cx, cy, (255, 214, 140), 0.0, t, eyes="closed")
    # wince mouth (wavy)
    pts = []
    for j in range(9): pts += P(mx - 60 + j * 15, my + (8 if j % 2 else -8))
    d.line(pts, fill=INK, width=int(9 * S), joint="curve")
    # sweat drop
    sy = cy - 140 + 60 * ((t * 0.8) % 1)
    d.polygon(P(cx + 250, sy - 40, cx + 225, sy + 10, cx + 275, sy + 10), fill=(140, 200, 255)); ell(d, cx + 250, sy + 12, 25, 25, fill=(140, 200, 255))
    # throbbing knee pain
    for s_ in (-1, 1):
        kx, ky = cx + s_ * 250, 1340
        ph = (t * 1.6) % 1
        for j in range(2):
            r = 50 + 90 * ((ph + j / 2) % 1); a = int(220 * (1 - (ph + j / 2) % 1))
            ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            od.ellipse(P(kx - r, ky - r, kx + r, ky + r), outline=(230, 50, 50, a), width=int(10 * S)); im.paste(ov, (0, 0), ov)
        d = ImageDraw.Draw(im)
        d.line(P(kx + s_ * 10, ky - 210, kx - s_ * 25, ky - 150, kx + s_ * 15, ky - 140, kx - s_ * 15, ky - 80), fill=(230, 50, 50), width=int(14 * S))
    return im

ALL = dict(cartoon_anger=anger, cartoon_calm=calm, cartoon_pause=pause, cartoon_lashout=lashout, cartoon_phone=phone, cartoon_free=free, cartoon_knees=knees)
for name in (sys.argv[2:] or ALL): render(name, ALL[name]); print("ok", name)
