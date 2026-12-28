"""hdrlib.py - shared colour/HDR helpers for the video-edit pipeline (no human step).

Used by hdrmeta.py, pagecopy.py, colourcheck.py, stillhlg.py; builds can `import hdrlib`:

    sys.path.insert(0, "/home/user/Claude/video-edit/tools"); import hdrlib
    vf = f"...,{hdrlib.IMG2HLG_VF}"          # photo/PNG -> HLG, correct range handling
    hdrlib.copy_amve(raw, master, out)       # byte-level, no re-encode

Sections:
  1. ISOBMFF/QuickTime box walking: colour boxes (colr, amve, mdcv, clli, dvcC/dvvC), streaming
     insertion of a box into the video sample entry with stco/co64 fixing (moov first or last).
  2. ffprobe helpers.
  3. Photo -> HLG: the one correct filter chain + numpy BT.2100/BT.2408 reference used by the self-test.
  4. Frame grabbing and comparison metrics (PSNR per plane, local 8x8-block error p95, means).
All pixel numbers are in 10-bit code values (8-bit sources are scaled x4) so thresholds are comparable.
"""
import json, os, shutil, struct, subprocess, sys, tempfile

# ----------------------------------------------------------------------------------------------
# 1. boxes
# ----------------------------------------------------------------------------------------------
VIDEO_ENTRIES = {b'hvc1', b'hev1', b'avc1', b'avc3', b'dvh1', b'dvhe', b'dva1', b'dvav', b'av01', b'vp09', b'apcn', b'apch'}
COLOUR_BOXES = (b'colr', b'amve', b'mdcv', b'clli', b'dvcC', b'dvvC', b'dvwC', b'pasp', b'fiel')


def _iter(f, start, end):
    """yield (pos, size, type, header_len) for boxes in [start, end)."""
    p = start
    while p + 8 <= end:
        f.seek(p)
        sz, t = struct.unpack('>I4s', f.read(8)); h = 8
        if sz == 1:
            sz = struct.unpack('>Q', f.read(8))[0]; h = 16
        elif sz == 0:
            sz = end - p
        if sz < h:
            break
        yield p, sz, t, h
        p += sz


def _find(f, pos, size, hdr, name):
    for q, s, t, h in _iter(f, pos + hdr, pos + size):
        if t == name:
            return q, s, t, h
    return None


def video_tracks(f):
    """Return list of dicts for each video trak: path (list of (pos,size,type,hdr) from moov to the
    sample entry), entry tuple, and the file's top-level layout."""
    f.seek(0, 2); L = f.tell()
    top = list(_iter(f, 0, L))
    moov = next((b for b in top if b[2] == b'moov'), None)
    if moov is None:
        raise ValueError('no moov box')
    out = []
    for trak in _iter(f, moov[0] + moov[3], moov[0] + moov[1]):
        if trak[2] != b'trak':
            continue
        mdia = _find(f, trak[0], trak[1], trak[3], b'mdia')
        if not mdia:
            continue
        hd = _find(f, mdia[0], mdia[1], mdia[3], b'hdlr')
        f.seek(hd[0] + hd[3] + 8)
        if f.read(4) != b'vide':
            continue
        minf = _find(f, mdia[0], mdia[1], mdia[3], b'minf')
        stbl = _find(f, minf[0], minf[1], minf[3], b'stbl')
        stsd = _find(f, stbl[0], stbl[1], stbl[3], b'stsd')
        ent = next(_iter(f, stsd[0] + stsd[3] + 8, stsd[0] + stsd[1]))   # first sample entry
        out.append(dict(path=[moov, trak, mdia, minf, stbl, stsd], entry=ent, top=top))
    return out


def entry_children(f, ent):
    """child boxes of a visual sample entry (78 bytes of VisualSampleEntry fields after the header)."""
    return list(_iter(f, ent[0] + ent[3] + 78, ent[0] + ent[1]))


def parse_box(f, b):
    p, s, t, h = b
    f.seek(p + h); d = f.read(min(s - h, 64))
    if t == b'colr':
        ct = d[:4]
        if ct in (b'nclx', b'nclc'):
            pr, tr, mx = struct.unpack('>HHH', d[4:10])
            r = dict(type=ct.decode(), primaries=pr, transfer=tr, matrix=mx)
            if ct == b'nclx':
                r['full_range'] = d[10] >> 7
            return r
        return dict(type=ct.decode(), icc_bytes=s - h - 4)
    if t == b'amve':
        ill, x, y = struct.unpack('>IHH', d[:8])
        return dict(lux=ill / 10000, x=round(x / 50000, 4), y=round(y / 50000, 4), raw=d[:8].hex())
    if t == b'clli':
        mc, mf = struct.unpack('>HH', d[:4]); return dict(max_cll=mc, max_fall=mf)
    if t == b'mdcv':
        v = struct.unpack('>8H2I', d[:24])
        return dict(primaries_xy=[round(a / 50000, 4) for a in v[:6]], white_xy=[round(a / 50000, 4) for a in v[6:8]],
                    max_lum=v[8] / 10000, min_lum=v[9] / 10000)
    if t in (b'dvcC', b'dvvC', b'dvwC'):
        prof = d[2] >> 1; lvl = ((d[2] & 1) << 5) | (d[3] >> 3); compat = d[4] >> 4
        return dict(dv_profile=prof, dv_level=lvl, bl_compat_id=compat, rpu=(d[3] >> 2) & 1)
    return dict(hex=d[:16].hex())


def colour_boxes(path):
    """dict: layout ('moov-first'|'mdat-first'), entries: [{entry, boxes:{type: parsed}}]"""
    with open(path, 'rb') as f:
        vt = video_tracks(f)
        if not vt:
            return dict(layout=None, entries=[])
        top = [b[2] for b in vt[0]['top']]
        layout = 'moov-first' if b'mdat' not in top or top.index(b'moov') < top.index(b'mdat') else 'mdat-first'
        ents = []
        for v in vt:
            boxes = {}
            for c in entry_children(f, v['entry']):
                if c[2] in COLOUR_BOXES:
                    boxes[c[2].decode()] = parse_box(f, c)
            ents.append(dict(entry=v['entry'][2].decode(), boxes=boxes))
        frag = b'moof' in top
        return dict(layout=layout, fragmented=frag, entries=ents)


def read_box_bytes(path, name=b'amve'):
    """Whole box (header+payload) of `name` in the first video sample entry, or None."""
    with open(path, 'rb') as f:
        vt = video_tracks(f)
        if not vt:
            return None
        for c in entry_children(f, vt[0]['entry']):
            if c[2] == name:
                f.seek(c[0]); return f.read(c[1])
    return None


def _bump_size(buf, off, hdr, delta):
    if hdr == 16:
        struct.pack_into('>Q', buf, off + 8, struct.unpack('>Q', buf[off + 8:off + 16])[0] + delta)
    else:
        n = struct.unpack('>I', buf[off:off + 4])[0] + delta
        if n >= 2 ** 32:
            raise ValueError('box would overflow 32-bit size')
        struct.pack_into('>I', buf, off, n)


def _shift_offsets(buf, start, end, threshold, delta):
    """shift stco/co64 entries >= threshold by delta inside moov buffer region [start,end)."""
    p = start; n_shift = 0
    while p + 8 <= end:
        sz, t = struct.unpack('>I4s', buf[p:p + 8]); h = 8
        if sz == 1:
            sz = struct.unpack('>Q', buf[p + 8:p + 16])[0]; h = 16
        if sz < 8:
            break
        if t in (b'trak', b'mdia', b'minf', b'stbl', b'edts'):
            n_shift += _shift_offsets(buf, p + h, p + sz, threshold, delta)
        elif t == b'stco':
            n = struct.unpack('>I', buf[p + h + 4:p + h + 8])[0]
            for i in range(n):
                o = p + h + 8 + 4 * i; v = struct.unpack('>I', buf[o:o + 4])[0]
                if v >= threshold:
                    if v + delta >= 2 ** 32:
                        raise ValueError('stco overflow; would need co64 conversion')
                    struct.pack_into('>I', buf, o, v + delta); n_shift += 1
        elif t == b'co64':
            n = struct.unpack('>I', buf[p + h + 4:p + h + 8])[0]
            for i in range(n):
                o = p + h + 8 + 8 * i; v = struct.unpack('>Q', buf[o:o + 8])[0]
                if v >= threshold:
                    struct.pack_into('>Q', buf, o, v + delta); n_shift += 1
        p += sz
    return n_shift


def _copy_range(fi, fo, start, length, bs=8 << 20):
    fi.seek(start)
    while length > 0:
        b = fi.read(min(bs, length))
        if not b:
            raise IOError('short read')
        fo.write(b); length -= len(b)


def insert_entry_box(src, dst, box, replace=True):
    """Stream-copy src -> dst with `box` (bytes, full box) added to (or replacing the same-type box in)
    the first video sample entry. Media bytes are untouched; chunk offsets are fixed when the moov sits
    before media data. Returns a short description."""
    name = box[4:8]
    with open(src, 'rb') as f:
        vt = video_tracks(f)
        if not vt:
            raise ValueError('no video track')
        if any(b[2] == b'moof' for b in vt[0]['top']):
            raise ValueError('fragmented MP4 (moof) not supported')
        path, ent = vt[0]['path'], vt[0]['entry']
        moov = path[0]
        old = next((c for c in entry_children(f, ent) if c[2] == name), None)
        if old and not replace:
            return 'already present, left unchanged'
        f.seek(moov[0]); buf = bytearray(f.read(moov[1]))
        rel = lambda p: p - moov[0]
        if old:
            delta = len(box) - old[1]
            buf[rel(old[0]):rel(old[0]) + old[1]] = box
        else:
            delta = len(box)
            ins = rel(ent[0] + ent[1])          # append at the end of the sample entry (Apple order: ..., colr, amve)
            buf[ins:ins] = box
        for b in path + [ent]:
            _bump_size(buf, rel(b[0]), b[3], delta)
        moov_end_old = moov[0] + moov[1]
        nshift = 0
        if delta:
            nshift = _shift_offsets(buf, moov[3], len(buf), moov_end_old, delta)
        f.seek(0, 2); L = f.tell()
        tmp = dst + '.part'
        with open(tmp, 'wb') as fo:
            _copy_range(f, fo, 0, moov[0])
            fo.write(buf)
            _copy_range(f, fo, moov_end_old, L - moov_end_old)
    os.replace(tmp, dst)
    return f"{'replaced' if old else 'inserted'} {name.decode()} ({len(box)} B), {nshift} chunk offsets shifted by {delta}"


def copy_amve(raw, src, dst):
    """Copy the raw's amve box into src's video sample entry -> dst. Returns (changed, message).
    If raw has no amve, or dst is not HLG/PQ, copies the file unchanged (if src!=dst) and says so."""
    box = read_box_bytes(raw, b'amve')
    if box is None:
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copyfile(src, dst)
        return False, 'raw has no amve box (SDR or exported/shared copy): nothing to copy, no-op'
    trc = probe_video(src).get('color_transfer')
    if trc not in ('arib-std-b67', 'smpte2084'):
        if os.path.abspath(src) != os.path.abspath(dst):
            shutil.copyfile(src, dst)
        return False, f'target is not HDR (transfer={trc}); amve only applies to HDR video, no-op'
    msg = insert_entry_box(src, dst, box, replace=True)
    p = parse_box_bytes(box)
    return True, f"amve {p['lux']} lux x={p['x']} y={p['y']}: {msg}"


def parse_box_bytes(box):
    import io
    f = io.BytesIO(box)
    return parse_box(f, (0, len(box), box[4:8], 8))


# ----------------------------------------------------------------------------------------------
# 2. probing
# ----------------------------------------------------------------------------------------------
def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', path],
                       capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def probe_video(path):
    j = probe(path)
    v = next(s for s in j['streams'] if s['codec_type'] == 'video')
    v = dict(v)
    v['duration_f'] = float(v.get('duration') or j['format']['duration'])
    n, d = v.get('avg_frame_rate', '0/1').split('/')
    if float(d) == 0 or float(n) == 0:
        n, d = v['r_frame_rate'].split('/')
    v['fps'] = float(n) / float(d)
    rot = 0
    for sd in v.get('side_data_list', []):
        if 'rotation' in sd:
            rot = int(sd['rotation'])
    v['rotation'] = rot
    w, h = v['width'], v['height']
    if rot % 180:
        w, h = h, w
    v['dw'], v['dh'] = w, h  # displayed size
    v['bits'] = 10 if '10' in v.get('pix_fmt', '') else (12 if '12' in v.get('pix_fmt', '') else 8)
    v['hdr'] = v.get('color_transfer') in ('arib-std-b67', 'smpte2084')
    v['has_audio'] = any(s['codec_type'] == 'audio' for s in j['streams'])
    return v


def first_frame_side_data(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-read_intervals', '%+#1', '-show_frames',
                        '-show_entries', 'frame=side_data_list', '-of', 'json', path], capture_output=True, text=True)
    try:
        fr = json.loads(r.stdout)['frames'][0]
    except Exception:
        return []
    return fr.get('side_data_list', [])


# ----------------------------------------------------------------------------------------------
# 3. photo -> HLG
# ----------------------------------------------------------------------------------------------
# Photo/PNG (sRGB, full-range RGB) -> HLG (BT.2020, arib-std-b67, limited 10-bit), SDR white -> HLG reference
# white (203 nits = 75 % HLG, ITU-R BT.2408).
#
# Two findings behind this design (see stillhlg.py selftest):
#  * the image must reach the converter as RGB (format=gbrp...). format=yuv420p first makes limited-range YUV,
#    which the old `rin=pc` chain read as full range: blacks at 113 instead of 64, white 693 instead of 721.
#  * zscale/zimg (ffmpeg 6.1 here) applies the HLG inverse OOTF per R,G,B channel instead of on luminance
#    (BT.2100 defines the OOTF on Y). Neutrals are right, but saturated colours lose ~10-13 % saturation
#    (skin x0.87). So the conversion is done by a 3D LUT computed from the BT.2100/BT.2408 maths below
#    (luminance-based inverse OOTF, gamma 1.2 at 1000 nits), then zscale only applies the RGB->YCbCr matrix.
LUT_N = 65
LUT_DIR = os.path.expanduser('~/.cache/video-edit-hdrlib')
# zscale-only chain (kept for reference / comparison; ~12 % desaturated colours, correct neutrals)
IMG2HLG_ZSCALE = "zscale=tin=iec61966-2-1:pin=709:t=arib-std-b67:p=2020:m=2020_ncl:r=tv:npl=203"


def ref_rgb_to_hlg_rgb(rgb01):
    """BT.2100/BT.2408 reference: sRGB-encoded 0..1 RGB (...,3) -> HLG-encoded BT.2020 R'G'B' 0..1."""
    import numpy as np
    c = np.clip(np.asarray(rgb01, np.float64), 0, 1)
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]])
    Fd = np.clip(lin @ M.T, 0, None) * 203.0 / 1000.0      # display light, 1.0 = 1000 nits
    Yd = 0.2627 * Fd[..., 0] + 0.6780 * Fd[..., 1] + 0.0593 * Fd[..., 2]
    g = 1.2
    Es = Fd * np.power(np.maximum(Yd, 1e-12), (1 - g) / g)[..., None]   # inverse OOTF on luminance
    Es = np.where(Yd[..., None] > 0, Es, 0)
    a, b, cc = 0.17883277, 0.28466892, 0.55991073
    return np.where(Es <= 1 / 12, np.sqrt(3 * np.maximum(Es, 0)), a * np.log(np.maximum(12 * Es - b, 1e-12)) + cc)


def img2hlg_lut(n=LUT_N):
    """write (once) and return the path of the sRGB -> HLG .cube LUT."""
    import numpy as np
    os.makedirs(LUT_DIR, exist_ok=True)
    p = os.path.join(LUT_DIR, f'srgb_to_hlg203_bt2408_{n}.cube')
    if not os.path.exists(p):
        g = np.linspace(0, 1, n)
        b, gg, r = np.meshgrid(g, g, g, indexing='ij')          # cube order: R fastest, then G, then B
        rgb = np.stack([r, gg, b], -1).reshape(-1, 3)
        out = ref_rgb_to_hlg_rgb(rgb)
        tmp = p + '.part'
        with open(tmp, 'w') as f:
            f.write(f'TITLE "sRGB to HLG BT.2100 (203 nit ref white, luminance inverse OOTF)"\nLUT_3D_SIZE {n}\n'
                    'DOMAIN_MIN 0 0 0\nDOMAIN_MAX 1 1 1\n')
            f.write('\n'.join(f'{x:.7f} {y:.7f} {z:.7f}' for x, y, z in out)); f.write('\n')
        os.replace(tmp, p)
    return p


def img2hlg_vf(out_fmt='yuv420p10le'):
    """ffmpeg filter chain: any image/SDR RGB input -> HLG BT.2020 limited range in out_fmt."""
    return (f"format=gbrp16le,lut3d=file={img2hlg_lut()}:interp=tetrahedral,"
            f"zscale=tin=arib-std-b67:pin=2020:rin=pc:t=arib-std-b67:p=2020:m=2020_ncl:r=tv,format={out_fmt}")


IMG2HLG_VF = img2hlg_vf()                 # 4:2:0 10-bit, ready to encode
IMG2HLG_VF444 = img2hlg_vf('yuv444p10le')  # for overlays / alpha composites


def ref_photo_to_hlg_codes(rgb8):
    """sRGB 8-bit (...,3) -> expected HLG 10-bit Y'CbCr codes (...,3) (BT.2020 NCL, limited range)."""
    import numpy as np
    E = ref_rgb_to_hlg_rgb(np.asarray(rgb8, np.float64) / 255.0)
    R, G, B = E[..., 0], E[..., 1], E[..., 2]
    Y = 0.2627 * R + 0.6780 * G + 0.0593 * B
    return np.stack([64 + 876 * Y, 512 + 896 * (B - Y) / 1.8814, 512 + 896 * (R - Y) / 1.4746], -1)


def hlg_codes_to_sdr_rgb(yuv):
    """inverse of ref_photo_to_hlg_codes (HLG 10-bit codes -> sRGB 0..1), used to check saturation round trip."""
    import numpy as np
    yuv = np.asarray(yuv, np.float64)
    Y = (yuv[..., 0] - 64) / 876; Cb = (yuv[..., 1] - 512) / 896; Cr = (yuv[..., 2] - 512) / 896
    R = Y + 1.4746 * Cr; B = Y + 1.8814 * Cb; G = (Y - 0.2627 * R - 0.0593 * B) / 0.6780
    E = np.clip(np.stack([R, G, B], -1), 0, 1)
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    Es = np.where(E <= 0.5, E * E / 3, (np.exp((E - c) / a) + b) / 12)
    Ys = 0.2627 * Es[..., 0] + 0.6780 * Es[..., 1] + 0.0593 * Es[..., 2]
    Fd = Es * np.power(np.maximum(Ys, 1e-12), 0.2)[..., None]
    lin2020 = Fd * 1000.0 / 203.0
    Mi = np.linalg.inv(np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0114], [0.0164, 0.0880, 0.8956]]))
    lin = np.clip(lin2020 @ Mi.T, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * np.power(lin, 1 / 2.4) - 0.055)


# ----------------------------------------------------------------------------------------------
# 4. frames and metrics
# ----------------------------------------------------------------------------------------------
def grab_yuv420(path, t, w, h, fps=None):
    """decode the frame at time t (s), scaled to w x h, return (Y, U, V) float arrays in 10-bit code values.
    Autorotation applies. Uses accurate seek (decode from previous keyframe)."""
    import numpy as np
    vf = f"scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le"
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t:.4f}', '-i', path, '-frames:v', '1', '-vf', vf,
           '-f', 'rawvideo', '-']
    b = subprocess.run(cmd, capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.uint16).astype(np.float64)
    n = w * h
    if a.size < n * 3 // 2:
        raise RuntimeError(f'no frame at {t} in {path}')
    Y = a[:n].reshape(h, w); U = a[n:n + n // 4].reshape(h // 2, w // 2); V = a[n + n // 4:n + n // 2].reshape(h // 2, w // 2)
    return Y, U, V


def block_err_p95(d, bs=8):
    """p95 over bs x bs blocks of |mean(signed diff)|: catches blotches/colour patches, not grain."""
    import numpy as np
    h, w = d.shape; h -= h % bs; w -= w % bs
    m = d[:h, :w].reshape(h // bs, bs, w // bs, bs).mean(axis=(1, 3))
    return float(np.percentile(np.abs(m), 95))


def psnr(a, b, peak=1023.0):
    import numpy as np
    mse = float(np.mean((a - b) ** 2))
    return 99.0 if mse <= 1e-9 else 10 * np.log10(peak * peak / mse)


def crop_frac(p, box):
    h, w = p.shape
    x0, y0, x1, y1 = box
    return p[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]


def compare_frames(A, B, crop=(0.25, 0.15, 0.75, 0.55)):
    """A, B: (Y,U,V) tuples (same size). Returns dict of metrics for whole frame and crop."""
    import numpy as np
    out = {}
    for region in ('frame', 'crop'):
        pa = A if region == 'frame' else tuple(crop_frac(p, crop) for p in A)
        pb = B if region == 'frame' else tuple(crop_frac(p, crop) for p in B)
        r = {}
        for name, x, y in zip('YUV', pa, pb):
            d = x - y
            r[f'mean_{name}'] = float(d.mean())
            r[f'p95blk_{name}'] = block_err_p95(d, 8 if name == 'Y' else 8)
            r[f'psnr_{name}'] = psnr(x, y)
        out[region] = r
    return out


def ffmpeg_psnr(dist, ref, w, h, segments=None):
    """Whole-file (or segment list [(t, dur)]) PSNR Y/U/V of dist vs ref, ref scaled to dist's w x h, 10-bit."""
    import re
    def run(ss=None, dur=None):
        pre = ['-ss', f'{ss}', '-t', f'{dur}'] if ss is not None else []
        cmd = ['ffmpeg', '-nostdin', '-v', 'info', '-hide_banner'] + pre + ['-i', dist] + pre + ['-i', ref, '-lavfi',
               f"[1:v]scale={w}:{h}:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le,setpts=PTS-STARTPTS[r];"
               f"[0:v]format=yuv420p10le,setpts=PTS-STARTPTS[d];[d][r]psnr=stats_file=-", '-an', '-f', 'null', '-']
        r = subprocess.run(cmd, capture_output=True, text=True)
        ys, us, vs, n = 0.0, 0.0, 0.0, 0
        for line in r.stdout.splitlines():
            m = re.search(r'mse_y:([\d.]+) mse_u:([\d.]+) mse_v:([\d.]+)', line)
            if m:
                ys += float(m.group(1)); us += float(m.group(2)); vs += float(m.group(3)); n += 1
        if n == 0:
            raise RuntimeError('psnr failed: ' + r.stderr[-800:])
        return ys, us, vs, n
    import math
    tot = [0.0, 0.0, 0.0, 0]
    for seg in (segments or [(None, None)]):
        y, u, v, n = run(*seg)
        tot = [tot[0] + y, tot[1] + u, tot[2] + v, tot[3] + n]
    n = tot[3]
    # psnr filter mse is normalised to (2^bits-1)^2 scale? It reports raw MSE in sample units of the input depth.
    pk = 1023.0
    f = lambda m: 99.0 if m <= 1e-12 else 10 * math.log10(pk * pk / m)
    return dict(psnr_Y=f(tot[0] / n), psnr_U=f(tot[1] / n), psnr_V=f(tot[2] / n), frames=n)
