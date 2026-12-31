#!/usr/bin/env python3
"""pagecopy.py - make the review-page copy (d/<id>.mp4) of a master, sized by bits per pixel, not by a fixed cap.

  pagecopy.py SRC OUT [--max-mb 30] [--amve-from RAW] [--auto [--raw RAW] [--map timeline.json]] [--allow-low]
              [--bpp 0.055] [--dry-run]

Format
  HDR source (HLG or PQ)  -> HEVC 10-bit (libx265, hvc1, yuv420p10le), same primaries/transfer/matrix tags,
                             mastering/CLL metadata copied for PQ, Apple `amve` copied (byte-level) from
                             --amve-from RAW, else from SRC, when present. Never converted to SDR.
  SDR source              -> H.264 High (libx264), same BT.709 tags.
  2-pass ABR, preset slow, +faststart, AAC audio (128k <=10 min, 80k <=30 min, 48k mono above).
Rate (printed)
  short side 720 (720x1280 / 1280x720), fps capped at 30. Video bitrate = bpp x W x H x fps with target
  0.055 bpp (~1.2 Mbit/s at 720x1280 24 fps; the 0.011 bpp 250k preview blotched; the full 3:26 pickup v3 at
  0.045 bpp just missed the gate, a 30 s segment at 0.05 passed), ceiling
  0.08 bpp. Over 15 min the page copy runs at 15 fps. --max-mb (MiB, default 30, hard limit 32 = page per-file limit) caps it; when the cap forces < 0.02 bpp
  the resolution steps down 720 -> 540 -> 360 instead of starving bits. Below 0.02 bpp even at 360 (long podcasts,
  ~30+ min in 30 MiB) it still makes the file but prints a LOW-BITS warning: expect soft picture and colour
  blocking; judge audio/content from it, judge colour from the master or a short full-quality excerpt.
--auto
  make -> colourcheck (metadata vs raw/master, PSNR and local block error vs master) -> on a quality FAIL
  raise bitrate x1.35 up to the cap, then step resolution down; up to 6 tries. Still failing: OUT is renamed
  "<OUT stem>.CHECK-FAIL.mp4" and exit 2 (metadata failures fail at once, bits cannot fix them).
  Luma-only (Y) fails at the size cap keep the current size with a note, never step down (Alex 31 Dec: soft = "over-edited").
  --allow-low (long-form only): a quality FAIL at the lowest rung becomes a warning (exit 0).
Exit: 0 ok, 1 usage/encode error, 2 check failed.
"""
import argparse, math, os, shutil, struct, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hdrlib

MiB = 1048576
RUNGS = tuple(int(x) for x in os.environ.get('PAGECOPY_RUNGS', '720,540,360').split(','))   # PAGECOPY_RUNGS=720: never step down (fail instead)
MIN_BPP, MAX_BPP = 0.02, 0.08


def even(x):
    return int(round(x / 2.0)) * 2


def dims(sw, sh, short):
    if sh >= sw:
        return short, even(short * sh / sw)
    return even(short * sw / sh), short


def audio_kbps(D):
    if os.environ.get('PAGECOPY_AKBPS'): return int(os.environ['PAGECOPY_AKBPS'])
    return 128 if D <= 600 else (80 if D <= 1800 else 48)   # 48k -> mono (speech)


def plan(v, max_mb, bpp):
    D = v['duration_f']; fps = min(v['fps'], 30.0)
    if D > 900:
        fps = min(fps, 15.0)        # long-form: half the frames, twice the bits per frame
    ab = audio_kbps(D) if v['has_audio'] else 0
    budget = (max_mb * MiB * 8 * 0.985 / D) / 1000 - ab   # kbit/s for video, 1.5 % container margin
    rungs = []
    for short in RUNGS:
        w, h = dims(v['dw'], v['dh'], short)
        if short > min(v['dw'], v['dh']):
            continue
        rungs.append((w, h))
    if not rungs:
        rungs = [(even(v['dw']), even(v['dh']))]
    for i, (w, h) in enumerate(rungs):
        px = w * h * fps
        want = min(bpp, MAX_BPP) * px / 1000
        if want <= budget:
            return dict(w=w, h=h, fps=fps, kbps=int(want), ab=ab, budget=int(budget), rung=i, rungs=rungs, capped=False, low=False)
        if budget * 1000 / px >= MIN_BPP or i == len(rungs) - 1:
            return dict(w=w, h=h, fps=fps, kbps=int(budget), ab=ab, budget=int(budget), rung=i, rungs=rungs, capped=True,
                        low=budget * 1000 / px < MIN_BPP)


def x265_hdr_params(src, v):
    trc = v['color_transfer']
    p = [f"colorprim={v.get('color_primaries', 'bt2020')}", f"transfer={trc}",
         f"colormatrix={v.get('color_space', 'bt2020nc')}", "range=limited", "log-level=error", "slow-firstpass=0",
         "cbqpoffs=-3", "crqpoffs=-3"]   # 31 Dec: a little more of the budget to chroma (pickup v5 720p copy: local U 6.6 > 6)
    if trc == 'smpte2084':
        cb = hdrlib.colour_boxes(src)['entries'][0]['boxes']
        m = hdrlib.read_box_bytes(src, b'mdcv'); c = hdrlib.read_box_bytes(src, b'clli')
        if m:
            g = struct.unpack('>8H2I', m[8:32])
            p.append(f"master-display=G({g[0]},{g[1]})B({g[2]},{g[3]})R({g[4]},{g[5]})WP({g[6]},{g[7]})L({g[8]},{g[9]})")
        if c:
            mc, mf = struct.unpack('>HH', c[8:12]); p.append(f"max-cll={mc},{mf}")
        p.append('hdr10=1')
    return ':'.join(p)


def encode(src, out, v, pl):
    tmpd = tempfile.mkdtemp(prefix='pagecopy_')
    vf = f"scale={pl['w']}:{pl['h']}:flags=lanczos"
    if v['fps'] > pl['fps'] + 0.5:
        vf += f",fps={pl['fps']}"
    tags = []
    for k, opt in (('color_primaries', '-color_primaries'), ('color_transfer', '-color_trc'), ('color_space', '-colorspace')):
        if v.get(k) and v[k] != 'unknown':
            tags += [opt, v[k]]
    tags += ['-color_range', 'tv']
    if v['hdr']:
        vf += ",format=yuv420p10le"
        venc = ['-c:v', 'libx265', '-preset', os.environ.get('PAGECOPY_PRESET', 'slow'), '-tag:v', 'hvc1']
        xp = x265_hdr_params(src, v)
        passes = [['-x265-params', f'{xp}:pass={n}:stats={tmpd}/x265.log'] for n in (1, 2)]
    else:
        vf += ",format=yuv420p"
        venc = ['-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high']
        passes = [['-pass', str(n), '-passlogfile', f'{tmpd}/x264'] for n in (1, 2)]
    rate = ['-b:v', f"{pl['kbps']}k", '-maxrate', f"{int(pl['kbps'] * 2.5)}k", '-bufsize', f"{int(pl['kbps'] * 5)}k"]
    base = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', src, '-map', '0:v:0', '-vf', vf] + venc + rate + tags
    subprocess.run(base + passes[0] + ['-an', '-f', 'mp4', '/dev/null'], check=True)
    aud = ['-map', '0:a:0?', '-c:a', 'aac', '-b:a', f"{pl['ab']}k"] + (['-ac', '1'] if pl['ab'] <= 48 else []) if pl['ab'] else ['-an']
    part = out + '.part.mp4'
    subprocess.run(base + passes[1] + aud + ['-movflags', '+faststart', part], check=True)
    shutil.rmtree(tmpd, ignore_errors=True)
    os.replace(part, out)


def add_amve(out, src, amve_from, v):
    if not v['hdr']:
        return 'SDR: no amve'
    for cand in [c for c in (amve_from, src) if c]:
        if hdrlib.read_box_bytes(cand, b'amve'):
            ch, msg = hdrlib.copy_amve(cand, out, out)
            return f'amve from {os.path.basename(cand)}: {msg}'
    return 'no amve in source/raw (nothing to copy)'


def describe(v, pl, max_mb):
    D = v['duration_f']; bpp = pl['kbps'] * 1000 / (pl['w'] * pl['h'] * pl['fps'])
    est = (pl['kbps'] + pl['ab']) * 1000 * D / 8 / MiB
    fmt = ('HEVC 10-bit hvc1 ' + v['color_transfer'] + '/' + v.get('color_primaries', '?')) if v['hdr'] else 'H.264 8-bit BT.709'
    s = (f"pagecopy plan: {fmt}, {pl['w']}x{pl['h']} @ {pl['fps']:g} fps, video {pl['kbps']} kbit/s = {bpp:.4f} bpp, "
         f"audio {pl['ab']} kbit/s, 2-pass preset slow; duration {D:.1f} s -> ~{est:.1f} MiB (cap {max_mb} MiB, "
         f"video budget {pl['budget']} kbit/s){' [cap-limited]' if pl['capped'] else ''}")
    if pl['rung']:
        s += (f"\n  stepped down to {pl['w']}x{pl['h']}: at the larger size the cap forced < {MIN_BPP} bpp, or (--auto) the larger"
              f" size failed the colour gate at the cap")
    if pl['low']:
        s += (f"\n  WARNING LOW-BITS: {bpp:.4f} bpp < {MIN_BPP} even at {pl['w']}x{pl['h']} ({D / 60:.0f} min in {max_mb} MiB)."
              f" Expect soft picture / colour blocking. Use this copy for content and audio; judge colour on the master"
              f" or a short excerpt (pagecopy.py on a 2-3 min clip). Splitting into parts multiplies the budget.")
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--max-mb', type=float, default=30.0)
    ap.add_argument("--bpp", type=float, default=0.055)
    ap.add_argument('--amve-from')
    ap.add_argument('--auto', action='store_true'); ap.add_argument('--raw'); ap.add_argument('--map')
    ap.add_argument('--allow-low', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    o = ap.parse_args()
    if o.max_mb > 32:
        print('max-mb > 32 MiB (page per-file limit): clamped to 32'); o.max_mb = 32.0
    v = hdrlib.probe_video(o.src)
    pl = plan(v, o.max_mb, o.bpp)
    print(describe(v, pl, o.max_mb))
    if o.dry_run:
        return 0
    tries = 0
    while True:
        tries += 1
        encode(o.src, o.out, v, pl)
        size = os.path.getsize(o.out)
        if size > o.max_mb * MiB:
            pl['kbps'] = int(pl['kbps'] * o.max_mb * MiB / size * 0.97); print(f'  over cap ({size / MiB:.2f} MiB), re-encoding at {pl["kbps"]}k')
            continue
        print('  ' + add_amve(o.out, o.src, o.amve_from or o.raw, v))
        print(f"  wrote {o.out}: {size / MiB:.2f} MiB")
        if not o.auto:
            return 0
        import colourcheck
        ok, rep = colourcheck.run(o.raw, o.src, o.out, o.map, None, 12, 0.0, colourcheck.CROP)
        if ok:
            print(f'AUTO: PASS after {tries} encode(s)'); return 0
        meta_fail = [f for f in rep['fails'] if not f.startswith('page:')]
        if meta_fail:
            print('AUTO: metadata/master FAIL, more bits cannot fix this:\n  - ' + '\n  - '.join(meta_fail)); break
        # Alex, 31 Dec (pickup v4 "over-edited"): v4's copy failed only Y (detail) at 720 and was stepped down to 540,
        # which kept 27 % of the raw's detail and looked smeared. Y-only fails at the size cap no longer step down:
        # the larger copy is kept with a note. Colour (U/V) fails still raise bits / step down / fail.
        y_only = all(('PSNR Y' in f) or ('local Y' in f) for f in rep['fails'])
        if y_only and (pl['kbps'] >= pl['budget'] * 0.99 or tries >= 3):
            print('AUTO: PASS (colour) after %d encode(s); luma detail below target (%s) but kept at %dx%d: '
                  'a smaller copy looks softer (Alex 31 Dec)' % (tries, '; '.join(rep['fails']), pl['w'], pl['h']))
            return 0
        if pl['low'] and o.allow_low and pl['rung'] == len(pl['rungs']) - 1 and pl['kbps'] >= pl['budget']:
            print('AUTO: WARNING quality below thresholds at the lowest rung (long-form, --allow-low): kept'); return 0
        if tries >= 6:
            break
        if pl['kbps'] < pl['budget'] * 0.99 and pl['kbps'] * 1000 / (pl['w'] * pl['h'] * pl['fps']) < 0.12:
            pl['kbps'] = int(min(pl['budget'], pl['kbps'] * 1.35)); pl['capped'] = pl['kbps'] >= pl['budget']
            print(f'AUTO: quality FAIL -> raising video bitrate to {pl["kbps"]}k')
        elif pl['rung'] < len(pl['rungs']) - 1:
            pl['rung'] += 1; pl['w'], pl['h'] = pl['rungs'][pl['rung']]
            pl['kbps'] = int(min(pl['budget'], o.bpp * pl['w'] * pl['h'] * pl['fps'] / 1000 * 1.35))
            print(f'AUTO: quality FAIL at the cap -> stepping down to {pl["w"]}x{pl["h"]} at {pl["kbps"]}k')
        else:
            break
        print(describe(v, pl, o.max_mb))
    bad = os.path.splitext(o.out)[0] + '.CHECK-FAIL.mp4'
    if os.path.exists(o.out):
        os.replace(o.out, bad)
    print(f'AUTO: FAIL. Page copy did not pass the colour gate; kept as {bad} (do NOT publish). Exit 2.')
    return 2


if __name__ == '__main__':
    sys.exit(main())
