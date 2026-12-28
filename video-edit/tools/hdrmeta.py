#!/usr/bin/env python3
"""hdrmeta.py - HDR container metadata, byte-level (no re-encode; decoded frames/audio unchanged).

  hdrmeta.py check FILE [FILE ...]        list colour boxes of the video sample entry (colr, amve, mdcv, clli,
                                          dvcC/dvvC), moov position, first-frame SEI side data (ambient, DV RPU, HDR)
  hdrmeta.py copy-amve RAW SRC [OUT]      copy RAW's Apple `amve` box (ambient viewing environment, TN3145) into
                                          SRC's video sample entry -> OUT (default: in place). Raw without amve
                                          (SDR, exported copy) or SDR target -> no-op with a note (exit 0).
                                          Handles moov at start (faststart, chunk offsets shifted) or end.
  hdrmeta.py verify A B                   packet-level md5 of every stream in A and B must match (proves only
                                          container boxes changed). Exit 1 if not.
Exit codes: 0 ok / no-op, 1 failure.
"""
import os, subprocess, sys, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hdrlib


def check(path):
    cb = hdrlib.colour_boxes(path)
    v = hdrlib.probe_video(path)
    print(f"{path}\n  stream: {v['codec_name']} {v.get('codec_tag_string')} {v['dw']}x{v['dh']} {v.get('pix_fmt')} "
          f"range={v.get('color_range')} prim={v.get('color_primaries')} trc={v.get('color_transfer')} "
          f"matrix={v.get('color_space')}  {'HDR' if v['hdr'] else 'SDR'}")
    print(f"  layout: {cb['layout']}{' FRAGMENTED' if cb.get('fragmented') else ''}")
    for e in cb['entries']:
        print(f"  sample entry {e['entry']}:")
        if not e['boxes']:
            print("    (no colour boxes)")
        for k, val in e['boxes'].items():
            print(f"    {k}: {val}")
        if v['hdr'] and 'amve' not in e['boxes']:
            print("    note: no amve (Apple players use their default ambient assumption)")
    sd = [s.get('side_data_type') for s in hdrlib.first_frame_side_data(path)]
    keep = [s for s in sd if any(k in s for k in ('Ambient', 'Dolby', 'Mastering', 'Content light', 'HDR'))]
    print(f"  first-frame SEI: {', '.join(keep) if keep else 'none'}")
    return cb


def md5_packets(path):
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', path, '-map', '0:v', '-map', '0:a?', '-c', 'copy',
                        '-f', 'streamhash', '-hash', 'md5', '-'], capture_output=True, text=True)
    return r.stdout.strip()


def main(a):
    if len(a) >= 2 and a[0] == 'check':
        for p in a[1:]:
            check(p)
        return 0
    if len(a) in (3, 4) and a[0] == 'copy-amve':
        raw, src = a[1], a[2]; out = a[3] if len(a) == 4 else src
        changed, msg = hdrlib.copy_amve(raw, src, out)
        print(('copy-amve: ' if changed else 'copy-amve (no-op): ') + msg)
        if changed:
            got = hdrlib.read_box_bytes(out, b'amve')
            if got != hdrlib.read_box_bytes(raw, b'amve'):
                print('ERROR: amve not found in output'); return 1
            if os.path.abspath(out) != os.path.abspath(src):
                ha, hb = md5_packets(src), md5_packets(out)
                if ha != hb or not ha:
                    print('ERROR: media packets differ after insertion'); return 1
                print('  verified: all video/audio packets md5-identical to SRC')
        return 0
    if len(a) == 3 and a[0] == 'verify':
        ha, hb = md5_packets(a[1]), md5_packets(a[2])
        print(ha); print(hb)
        ok = ha == hb and bool(ha)
        print('IDENTICAL media packets' if ok else 'DIFFERENT'); return 0 if ok else 1
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
