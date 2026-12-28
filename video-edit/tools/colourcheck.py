#!/usr/bin/env python3
"""colourcheck.py - automatic colour gate: raw -> master -> review-page copy. Exit 1 on any FAIL.

  colourcheck.py RAW MASTER PAGECOPY [--map timeline.json | --pairs OUT:SRC,OUT:SRC ...]
                 [--frames 12] [--ref-start 0] [--crop x0,y0,x1,y1] [--json report.json]
  Use "-" to skip RAW or PAGECOPY (e.g. `colourcheck.py - MASTER PAGECOPY`, or `colourcheck.py RAW MASTER -`).

Checks
  metadata  master and page copy carry the raw's transfer/primaries/matrix; when the raw has Apple `amve`,
            both must carry it byte-identical (hdrmeta.py copy-amve). SDR raw -> SDR files expected.
  master vs raw (needs --map or --pairs; frames matched by timestamp, best of -1/0/+1 raw frame, both scaled
            to half the master size): centre/face crop: p95 of per-8x8-block mean |diff| for Y, U, V <= 4
            (10-bit codes), averaged over the sampled frames; means reported.
            b-roll intervals from the map are skipped. Whole-frame numbers are informational (captions).
  page copy vs master (same timeline; --ref-start S if the copy starts S seconds into the master):
            whole-file PSNR (ffmpeg psnr, master scaled to the copy's size; files > 10 min: 8 x 15 s segments)
            Y >= 38 dB, U and V >= 45 dB; sampled frames, crop and whole frame: p95 local chroma (U,V) <= 6,
            p95 local Y <= 8. All values in 10-bit code values (8-bit files are scaled x4).
--map: an edit-notes .txt with a CUT LIST (+ 'B-roll / pop-ups' lines, skipped), or the build's timeline.json ({"cuts": [[src_in, src_out], ...], "out": [out_in, ...], "broll": [[a, b, name], ...]}).
--pairs: explicit out_time:src_time pairs (seconds).
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hdrlib

TH = dict(raw_p95=4.0, psnr_Y=38.0, psnr_UV=45.0, page_p95_C=6.0, page_p95_Y=8.0)
CROP = (0.25, 0.15, 0.75, 0.55)


def scale8(t, bits):
    return t  # grab_yuv420 always returns 10-bit codes (format=yuv420p10le conversion scales 8-bit by 4)


def _ts(x):
    p = x.split(':'); return sum(float(a) * 60 ** i for i, a in enumerate(reversed(p)))


def read_map(path):
    """timeline.json, or an edit-notes .txt with a CUT LIST ('src a - b -> out c - d') and optional
    'B-roll / pop-ups' interval lines (output time). Returns cuts [(src_in, src_out)], outs [out_in], excl [(a,b)]."""
    import re
    if path.endswith('.json'):
        j = json.load(open(path))
        ex = [(b[0], b[1]) for b in j.get('broll', [])]
        if j.get('popup'):
            ex.append((j['popup'][0], j['popup'][-1]))
        return [tuple(c) for c in j['cuts']], j['out'], ex
    T = r'(\d+:\d+(?:\.\d+)?)'
    cuts, outs, ex, inb = [], [], [], False
    for line in open(path, encoding='utf-8', errors='replace'):
        m = re.search(rf'src\s+{T}\s*-\s*{T}\s*->\s*out\s+{T}\s*-\s*{T}', line)
        if m:
            cuts.append((_ts(m.group(1)), _ts(m.group(2)))); outs.append(_ts(m.group(3))); continue
        if re.search(r'b-roll|pop-up|overlay', line, re.I) and line.strip().endswith(':'):
            inb = True; continue
        if inb:
            m = re.match(rf'\s+{T}\s*-\s*{T}\s', line)
            if m:
                ex.append((_ts(m.group(1)), _ts(m.group(2)))); continue
            if line.strip():
                inb = False
    if not cuts:
        raise ValueError(f'no cut list found in {path}')
    return cuts, outs, ex


def pairs_from_map(path, n, fps):
    cuts, outs, broll = read_map(path)
    cand = []
    for (s0, s1), o0 in zip(cuts, outs):
        o1 = o0 + (s1 - s0)
        k0, k1 = int((o0 + 0.35) * fps), int((o1 - 0.35) * fps)
        for k in range(k0, k1):
            t = (k + 0.5) / fps
            if any(a - 0.1 <= t <= b + 0.1 for a, b in broll):
                continue
            cand.append((t, s0 + (t - o0)))
    if not cand:
        return []
    step = max(1, len(cand) // n)
    return cand[step // 2::step][:n]


def meta_check(raw, master, page):
    res, fails = [], []
    files = [('raw', raw), ('master', master), ('page', page)]
    info = {k: (hdrlib.probe_video(p), hdrlib.read_box_bytes(p, b'amve')) for k, p in files if p}
    ref_k = 'raw' if raw else 'master'
    rv, ramve = info[ref_k]
    for k, (v, amve) in info.items():
        tags = (v.get('color_transfer'), v.get('color_primaries'), v.get('color_space'))
        line = f"{k:6s} trc={tags[0]} prim={tags[1]} matrix={tags[2]} range={v.get('color_range')} amve={'yes' if amve else 'no'}"
        if k != ref_k:
            rt = (rv.get('color_transfer'), rv.get('color_primaries'), rv.get('color_space'))
            if tags != rt:
                fails.append(f'{k}: colour tags {tags} != {ref_k} {rt}')
            if ramve and amve != ramve:
                fails.append(f'{k}: amve missing or different from {ref_k} (fix: hdrmeta.py copy-amve)')
            if v.get('color_range') not in (None, 'tv', 'unknown') and rv.get('color_range') == 'tv':
                fails.append(f'{k}: range {v.get("color_range")} != tv')
        res.append(line)
    return res, fails


def agg(frames, region, key):
    vals = [f[region][key] for f in frames]
    return sum(vals) / len(vals), max(vals)


def raw_vs_master(raw, master, pairs, crop):
    """compare at half the master size (scaler/chroma-siting differences between the build's scaler and ours
    would otherwise dominate); for each pair the raw frame at -1/0/+1 frame is tried and the best kept, so 0.01 s
    rounding in a notes cut list cannot misalign a frame."""
    mv = hdrlib.probe_video(master); rv = hdrlib.probe_video(raw)
    w, h = even2(mv['dw'] // 2), even2(mv['dh'] // 2)
    frames = []
    for ot, st in pairs:
        A = hdrlib.grab_yuv420(master, ot, w, h)
        best = None
        for d in (0, -1, 1):
            B = hdrlib.grab_yuv420(raw, max(0.0, st + d / rv['fps']), w, h)
            r = hdrlib.compare_frames(A, B, crop); r['offset'] = d
            if best is None or r['crop']['p95blk_Y'] < best['crop']['p95blk_Y']:
                best = r
            if best['crop']['p95blk_Y'] < 4:
                break
        frames.append(best)
    return frames


def even2(x):
    return int(x) // 2 * 2


def page_vs_master(master, page, nframes, ref_start, crop):
    pv = hdrlib.probe_video(page)
    w, h = pv['dw'], pv['dh']; D = pv['duration_f']; fps = pv['fps']
    frames = []
    for i in range(nframes):
        t = (int(((i + 0.5) / nframes) * D * fps) + 0.5) / fps
        A = hdrlib.grab_yuv420(page, t, w, h); B = hdrlib.grab_yuv420(master, t + ref_start, w, h)
        frames.append(hdrlib.compare_frames(A, B, crop))
    segs = None
    if D > 600:
        segs = [(ref_start + (i + 0.5) * D / 8 - 7.5, 15) for i in range(8)]
    if ref_start or segs:
        # psnr on matching segments: dist at t, ref at t + ref_start
        import math
        segs = segs or [(ref_start, D)]
        tot = [0, 0, 0, 0]
        for (s, dur) in segs:
            r = _psnr_seg(page, master, w, h, s - ref_start, s, dur)
            tot = [tot[0] + r[0], tot[1] + r[1], tot[2] + r[2], tot[3] + r[3]]
        f = lambda m: 99.0 if m <= 1e-12 else 10 * math.log10(1023 ** 2 / m)
        ps = dict(psnr_Y=f(tot[0] / tot[3]), psnr_U=f(tot[1] / tot[3]), psnr_V=f(tot[2] / tot[3]), frames=tot[3])
    else:
        ps = hdrlib.ffmpeg_psnr(page, master, w, h)
    return frames, ps, (w, h)


def _psnr_seg(dist, ref, w, h, ds, rs, dur):
    import re, subprocess
    cmd = ['ffmpeg', '-nostdin', '-v', 'info', '-hide_banner', '-ss', f'{max(ds, 0)}', '-t', f'{dur}', '-i', dist,
           '-ss', f'{rs}', '-t', f'{dur}', '-i', ref, '-lavfi',
           f"[1:v]scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le,setpts=PTS-STARTPTS[r];"
           f"[0:v]format=yuv420p10le,setpts=PTS-STARTPTS[d];[d][r]psnr=stats_file=-", '-an', '-f', 'null', '-']
    r = subprocess.run(cmd, capture_output=True, text=True)
    y = u = v = 0.0; n = 0
    for line in r.stdout.splitlines():
        m = re.search(r'mse_y:([\d.]+) mse_u:([\d.]+) mse_v:([\d.]+)', line)
        if m:
            y += float(m.group(1)); u += float(m.group(2)); v += float(m.group(3)); n += 1
    if not n:
        raise RuntimeError('psnr failed: ' + r.stderr[-600:])
    return y, u, v, n


def run(raw, master, page, mapf=None, pairs=None, nframes=12, ref_start=0.0, crop=CROP, quiet=False):
    """returns (ok, report dict). Used by pagecopy.py --auto too."""
    say = (lambda *a: None) if quiet else print
    rep = dict(fails=[])
    lines, mf = meta_check(raw, master, page)
    say('METADATA'); [say('  ' + l) for l in lines]
    rep['meta'] = lines; rep['fails'] += mf
    if raw and (mapf or pairs):
        if mapf:
            pairs = pairs_from_map(mapf, nframes, hdrlib.probe_video(master)['fps'])
        fr = raw_vs_master(raw, master, pairs, crop)
        rep['raw_master'] = dict(pairs=pairs, frames=fr)
        nofs = sum(1 for f in fr if f['offset'])
        say(f'MASTER vs RAW ({len(pairs)} matched frames, crop {crop}' + (f', {nofs} needed a 1-frame shift)' if nofs else ')'))
        for reg in ('crop', 'frame'):
            s = '  ' + f'{reg:5s} ' + '  '.join(
                f"{c}: mean {agg(fr, reg, 'mean_' + c)[0]:+.2f} p95blk {agg(fr, reg, 'p95blk_' + c)[0]:.2f} (max {agg(fr, reg, 'p95blk_' + c)[1]:.2f})"
                for c in 'YUV')
            say(s)
        for c in 'YUV':
            m = agg(fr, 'crop', 'p95blk_' + c)[0]
            if m > TH['raw_p95']:
                rep['fails'].append(f'master vs raw: crop p95 local {c} {m:.2f} > {TH["raw_p95"]}')
    elif raw:
        say('MASTER vs RAW: pixel check skipped (no --map/--pairs); metadata only')
    if page:
        fr, ps, (w, h) = page_vs_master(master, page, nframes, ref_start, crop)
        rep['page_master'] = dict(psnr=ps, frames=fr)
        say(f'PAGE COPY vs MASTER ({w}x{h}; PSNR over {ps["frames"]} frames, local error over {len(fr)} sampled frames)')
        say(f"  PSNR Y {ps['psnr_Y']:.2f}  U {ps['psnr_U']:.2f}  V {ps['psnr_V']:.2f} dB")
        for reg in ('crop', 'frame'):
            say('  ' + f'{reg:5s} ' + '  '.join(
                f"{c}: mean {agg(fr, reg, 'mean_' + c)[0]:+.2f} p95blk {agg(fr, reg, 'p95blk_' + c)[0]:.2f} (max {agg(fr, reg, 'p95blk_' + c)[1]:.2f})"
                for c in 'YUV'))
        if ps['psnr_Y'] < TH['psnr_Y']:
            rep['fails'].append(f"page: PSNR Y {ps['psnr_Y']:.2f} < {TH['psnr_Y']}")
        for c in 'UV':
            if ps['psnr_' + c] < TH['psnr_UV']:
                rep['fails'].append(f"page: PSNR {c} {ps['psnr_' + c]:.2f} < {TH['psnr_UV']}")
        for reg in ('crop', 'frame'):
            for c in 'UV':
                m = agg(fr, reg, 'p95blk_' + c)[0]
                if m > TH['page_p95_C']:
                    rep['fails'].append(f'page: {reg} p95 local {c} {m:.2f} > {TH["page_p95_C"]}')
            m = agg(fr, reg, 'p95blk_Y')[0]
            if m > TH['page_p95_Y']:
                rep['fails'].append(f'page: {reg} p95 local Y {m:.2f} > {TH["page_p95_Y"]}')
    ok = not rep['fails']
    say('RESULT: ' + ('PASS' if ok else 'FAIL\n  - ' + '\n  - '.join(rep['fails'])))
    return ok, rep


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('raw'); ap.add_argument('master'); ap.add_argument('page')
    ap.add_argument('--map'); ap.add_argument('--pairs', nargs='*')
    ap.add_argument('--frames', type=int, default=12); ap.add_argument('--ref-start', type=float, default=0.0)
    ap.add_argument('--crop', default=','.join(map(str, CROP))); ap.add_argument('--json')
    o = ap.parse_args()
    raw = None if o.raw == '-' else o.raw; page = None if o.page == '-' else o.page
    pairs = None
    if o.pairs:
        pairs = [tuple(float(x) for x in p.split(':')) for s in o.pairs for p in s.split(',') if p]
    crop = tuple(float(x) for x in o.crop.split(','))
    ok, rep = run(raw, o.master, page, o.map, pairs, o.frames, o.ref_start, crop)
    if o.json:
        json.dump(rep, open(o.json, 'w'), indent=1, default=str)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
