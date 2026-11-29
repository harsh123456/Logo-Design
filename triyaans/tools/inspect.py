#!/usr/bin/env python3
"""Geometry inspector for logo SVGs: renders via rsvg-convert and reports, in viewBox units,
   (a) ink runs per scanline for a region, (b) overall bbox, (c) a compact ASCII map.
   Lets a text-only model actually 'see' its own vector work.

usage:
  python3 inspect.py file.svg                     # bbox + ASCII map of whole canvas
  python3 inspect.py file.svg --crop x0,y0,x1,y1  # scanline runs inside the crop
  python3 inspect.py file.svg --map 120           # ASCII map with N columns
"""
import argparse, hashlib, os, re, struct, subprocess, sys, zlib

TMP = '/tmp/_logoinspect'
os.makedirs(TMP, exist_ok=True)

def png_rgb(path, w, h, vb=None):
    src = path
    if vb:
        src = os.path.join(TMP, 'crop_%s.svg' % hashlib.md5((path + vb).encode()).hexdigest()[:10])
        d = open(path, encoding='utf-8').read()
        open(src, 'w').write(re.sub(r'viewBox="[^"]*"', 'viewBox="%s"' % vb, d))
    out = os.path.join(TMP, 'r_%s_%dx%d.png' % (hashlib.md5(open(src, 'rb').read()).hexdigest()[:10], w, h))
    subprocess.run(['rsvg-convert', '-f', 'png', '-w', str(w), '-h', str(h), src, '-o', out], check=True)
    return out

def read_png(path):
    d = open(path, 'rb').read(); pos = 8; idat = b''; W = H = ct = 0
    while pos < len(d):
        ln = struct.unpack('>I', d[pos:pos + 4])[0]; typ = d[pos + 4:pos + 8]; data = d[pos + 8:pos + 8 + ln]
        if typ == b'IHDR': W, H, depth, ct = struct.unpack('>IIBB', data[:10])
        if typ == b'IDAT': idat += data
        pos += 12 + ln
    raw = zlib.decompress(idat); ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]; stride = W * ch
    out = bytearray(); prev = bytearray(stride); i = 0
    for _ in range(H):
        f = raw[i]; i += 1; line = bytearray(raw[i:i + stride]); i += stride
        for x in range(stride):
            a = line[x - ch] if x >= ch else 0; b = prev[x]; c = prev[x - ch] if x >= ch else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        prev = line; out += line
    px = []
    for y in range(H):
        row = []
        for x in range(W):
            o = y * stride + x * ch
            if ch >= 3:
                a = out[o + 3] / 255.0 if ch == 4 else 1.0
                v = (0.299 * out[o] + 0.587 * out[o + 1] + 0.114 * out[o + 2]) * a + 255 * (1 - a)
            elif ch == 2:
                a = out[o + 1] / 255.0; v = out[o] * a + 255 * (1 - a)
            else: v = out[o]
            row.append(v)
        px.append(row)
    return px

def viewbox(path):
    d = open(path, encoding='utf-8').read()
    m = re.search(r'viewBox="([\d\.\-\s,e]+)"', d)
    return [float(v) for v in m.group(1).split()] if m else None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('file'); ap.add_argument('--crop'); ap.add_argument('--map', type=int, default=0)
    ap.add_argument('--rows', type=int, default=48); ap.add_argument('--cols', type=int, default=200)
    a = ap.parse_args()
    vb = viewbox(a.file) or [0, 0, 256, 256]
    x0, y0, w0, h0 = vb
    print(f"{os.path.basename(a.file)}  viewBox {vb}  aspect {w0/h0:.3f}")

    if a.crop:
        cx0, cy0, cx1, cy1 = [float(v) for v in a.crop.split(',')]
        cw, chh = cx1 - cx0, cy1 - cy0
        px = read_png(png_rgb(a.file, a.cols, a.rows, f"{cx0} {cy0} {cw} {chh}"))
        for y in range(a.rows):
            runs = []; s = None
            for x in range(a.cols):
                ink = px[y][x] < 170
                if ink and s is None: s = x
                if not ink and s is not None: runs.append((s, x - 1)); s = None
            if s is not None: runs.append((s, a.cols - 1))
            if runs:
                print(f"y={cy0+y*chh/a.rows:6.1f} " + " ".join(
                    f"[{cx0+u*cw/a.cols:5.1f}-{cx0+v*cw/a.cols:5.1f}]" for u, v in runs))
        return

    cols = a.map or 100
    rows = max(6, int(round(cols * h0 / w0 * 0.5)))
    px = read_png(png_rgb(a.file, cols, rows))
    ramp = ' .:-=+*#%@'
    for row in px:
        print(''.join(ramp[min(9, int((255 - v) / 255 * 9.999))] for v in row))

if __name__ == '__main__':
    main()
