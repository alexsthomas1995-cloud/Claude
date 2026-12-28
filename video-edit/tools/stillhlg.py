#!/usr/bin/env python3
"""stillhlg.py - the correct photo -> HLG conversion (and its self-test).

  stillhlg.py selftest                 synthetic patch chart through hdrlib.IMG2HLG_VF; checks black=64,
                                       SDR white -> HLG reference white (~721 = 75% HLG, 203 nits), grey/colour
                                       patches vs the numpy BT.2100/BT.2408 reference, saturation round trip
                                       within 3 %. Also shows that the old yuv420p+rin=pc chain FAILS. Exit 1 on fail.
  stillhlg.py convert IMG OUT.mp4 [--dur 5] [--fps 24] [--size 1080x1920]
                                       still -> 10-bit HLG clip (x265 crf 6, hvc1, HLG tags), scaled to cover+crop.

In a build, do not hand-write the chain; import it:
    sys.path.insert(0, "/home/user/Claude/video-edit/tools"); from hdrlib import IMG2HLG_VF, IMG2HLG_VF444
    vf = f"scale=...,zoompan=...,{IMG2HLG_VF}"        # IMG2HLG_VF starts with format=gbrp (full-range RGB)
Rule: the image must reach zscale as RGB (format=gbrp). Never format=yuv420p before it: that makes
limited-range YUV which a rin=pc chain reads as full range (milky blacks ~113, white ~693, chroma ~90 %).
"""
import os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hdrlib

PATCHES = [('black', (0, 0, 0)), ('white', (255, 255, 255)), ('grey18', (118, 118, 118)), ('grey50', (188, 188, 188)),
           ('red', (200, 40, 40)), ('green', (40, 170, 60)), ('blue', (40, 60, 200)), ('skin', (224, 172, 150)),
           ('orange', (240, 140, 30)), ('darkskin', (120, 80, 60))]
PS = 32  # patch size (px)


def _chart(path):
    from PIL import Image
    im = Image.new('RGB', (PS * len(PATCHES), PS))
    for i, (_, c) in enumerate(PATCHES):
        im.paste(c, (i * PS, 0, (i + 1) * PS, PS))
    im.save(path)


def _run_chain(png, vf):
    import numpy as np
    w, h = PS * len(PATCHES), PS
    b = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', png, '-vf', vf + ',format=yuv444p10le', '-frames:v', '1',
                        '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.uint16).astype(np.float64).reshape(3, h, w)
    return [a[:, 8:24, i * PS + 8:i * PS + 24].reshape(3, -1).mean(1) for i in range(len(PATCHES))]


def _sat(rgb):
    import numpy as np
    rgb = np.asarray(rgb, float); mx, mn = rgb.max(), rgb.min()
    return 0.0 if mx <= 0 else (mx - mn) / mx


def selftest(verbose=True):
    import numpy as np
    d = tempfile.mkdtemp(prefix='stillhlg_')
    png = os.path.join(d, 'chart.png'); _chart(png)
    chains = {'correct (hdrlib.IMG2HLG_VF)': hdrlib.IMG2HLG_VF,
              'zscale-only gbrp chain (desaturates, must fail)': 'format=gbrp,' + hdrlib.IMG2HLG_ZSCALE,
              'OLD yuv420p + rin=pc (must fail)': 'format=yuv420p,zscale=tin=709:min=470bg:pin=709:rin=pc:t=arib-std-b67:p=2020:m=2020_ncl:r=tv:npl=203'}
    ref = hdrlib.ref_photo_to_hlg_codes(np.array([c for _, c in PATCHES], float))
    results = {}
    for name, vf in chains.items():
        got = _run_chain(png, vf)
        fails = []
        if verbose:
            print(f"\n{name}\n  patch      in RGB          HLG Y/Cb/Cr got            reference           sat in->out")
        for i, (pn, c) in enumerate(PATCHES):
            g = got[i]; r = ref[i]
            back = hdrlib.hlg_codes_to_sdr_rgb(g) * 255
            s_in, s_out = _sat(c), _sat(back)
            sat_ratio = (s_out / s_in) if s_in > 0.05 else 1.0
            dy, dc = abs(g[0] - r[0]), max(abs(g[1] - r[1]), abs(g[2] - r[2]))
            bad = []
            if pn == 'black' and abs(g[0] - 64) > 2: bad.append('black!=64')
            if pn == 'white' and not (712 <= g[0] <= 730): bad.append('white not ~721 (75% HLG)')
            if dy > 6: bad.append(f'Y off ref by {dy:.0f}')
            if dc > 6: bad.append(f'chroma off ref by {dc:.0f}')
            if abs(sat_ratio - 1) > 0.03: bad.append(f'saturation x{sat_ratio:.3f}')
            fails += [f'{pn}: {b}' for b in bad]
            if verbose:
                print(f"  {pn:9s} {str(c):15s} {g[0]:6.1f} {g[1]:6.1f} {g[2]:6.1f}   {r[0]:6.1f} {r[1]:6.1f} {r[2]:6.1f}   "
                      f"{s_in:.3f}->{s_out:.3f} {'  <- ' + '; '.join(bad) if bad else ''}")
        results[name] = fails
        if verbose:
            print(f"  => {'PASS' if not fails else 'FAIL (' + str(len(fails)) + ')'}")
    ok_correct = not results['correct (hdrlib.IMG2HLG_VF)']
    ok_old_fails = bool(results['OLD yuv420p + rin=pc (must fail)']) and bool(results['zscale-only gbrp chain (desaturates, must fail)'])
    print(f"\nSELFTEST {'PASS' if ok_correct and ok_old_fails else 'FAIL'}: correct chain "
          f"{'passes' if ok_correct else 'FAILS'}, old chains {'fail as expected' if ok_old_fails else 'unexpectedly pass'}")
    return ok_correct and ok_old_fails


def convert(img, out, dur=5.0, fps=24, size='1080x1920'):
    w, h = size.split('x')
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={w}:{h},setsar=1,"
          f"{hdrlib.IMG2HLG_VF}")
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-loop', '1', '-framerate', str(fps), '-t', str(dur), '-i', img,
           '-vf', vf, '-c:v', 'libx265', '-crf', '6', '-preset', 'medium', '-pix_fmt', 'yuv420p10le', '-tag:v', 'hvc1',
           '-x265-params', 'colorprim=bt2020:transfer=arib-std-b67:colormatrix=bt2020nc:range=limited:log-level=error',
           '-color_primaries', 'bt2020', '-color_trc', 'arib-std-b67', '-colorspace', 'bt2020nc', '-color_range', 'tv', out]
    subprocess.run(cmd, check=True)
    print(f'wrote {out} ({vf})')


def main(a):
    if a[:1] == ['selftest']:
        return 0 if selftest() else 1
    if a[:1] == ['convert'] and len(a) >= 3:
        import argparse
        p = argparse.ArgumentParser(); p.add_argument('img'); p.add_argument('out')
        p.add_argument('--dur', type=float, default=5); p.add_argument('--fps', type=int, default=24)
        p.add_argument('--size', default='1080x1920')
        o = p.parse_args(a[1:]); convert(o.img, o.out, o.dur, o.fps, o.size); return 0
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
