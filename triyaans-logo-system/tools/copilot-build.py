"""Build Triyaans round-1 concept SVGs.

Artwork is authored as stroked/filled primitives (readable geometry), then flattened with picosvg +
skia-pathops into outlined, boolean-merged single paths: no strokes, no text, no masks in the output.

Run: /tmp/tv/bin/python tools/copilot-build.py   (venv with `pip install picosvg`)
"""
import math
import os

import pathops
from picosvg import svg_pathops as so
from picosvg.svg import SVG
from picosvg.svg_types import SVGPath

OUT = os.path.join(os.path.dirname(__file__), "..", "svg")
NS = 'xmlns="http://www.w3.org/2000/svg"'
W = 24  # wordmark stroke (x-height 100)


# ---------- geometry helpers ----------
def S(d, w=W):
    return (f'<path d="{d}" fill="none" stroke="#000" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"/>')


def F(d, rule="nonzero"):
    return f'<path d="{d}" fill="#000" fill-rule="{rule}"/>'


def C(cx, cy, r):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#000"/>'


def G(snippet, t):
    return f'<g transform="{t}">{snippet}</g>'


def flat(snippet):
    """Snippet -> one union pathops.Path (strokes expanded, transforms applied)."""
    svg = SVG.fromstring(f'<svg {NS} viewBox="-4000 -4000 8000 8000">{snippet}</svg>').topicosvg()
    out = pathops.Path()
    for sh in svg.shapes():
        out = pathops.op(out, so.skia_path(sh.as_cmd_seq(), sh.fill_rule), pathops.PathOp.UNION)
    return out


def art(pos, neg=""):
    p = flat(pos)
    if neg:
        p = pathops.op(p, flat(neg), pathops.PathOp.DIFFERENCE)
    return p


def d_of(path):
    sp = SVGPath()
    for cmd, args in so.svg_commands(path):
        sp._add_cmd(cmd, *args)
    return sp.round_floats(2).d


def P(path):
    return F(d_of(path))


def save(name, title, body, vb="0 0 256 256"):
    w, h = vb.split()[2:]
    svg = (f'<svg {NS} viewBox="{vb}" width="{w}" height="{h}" role="img" aria-labelledby="title">\n'
           f'  <title id="title">{title}</title>\n  {body}\n</svg>\n')
    with open(os.path.join(OUT, "copilot-" + name), "w") as f:
        f.write(svg)


def vesica(cx, cy, length, width, angle):
    """Pointed oval (grain / leaf) centred at cx,cy, long axis at `angle` degrees."""
    half = length / 2
    s = width / 2
    r = (half * half + s * s) / (2 * s)
    a = math.radians(angle)
    x1, y1 = cx - half * math.cos(a), cy - half * math.sin(a)
    x2, y2 = cx + half * math.cos(a), cy + half * math.sin(a)
    return F(f"M{x1:.2f} {y1:.2f} A{r:.2f} {r:.2f} 0 0 1 {x2:.2f} {y2:.2f} "
             f"A{r:.2f} {r:.2f} 0 0 1 {x1:.2f} {y1:.2f} Z")


def leaflet(bx, by, length, width, angle):
    """Curry leaflet: round base at (bx,by), pointed tip `length` away along `angle`."""
    r = width / 2
    a = math.radians(angle)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    cx, cy = bx + ux * r, by + uy * r
    tx, ty = bx + ux * length, by + uy * length
    p1 = (cx + nx * r, cy + ny * r)
    p2 = (cx - nx * r, cy - ny * r)
    k = (length - r) * 0.55
    q1 = (p1[0] + ux * k, p1[1] + uy * k)
    q2 = (p2[0] + ux * k, p2[1] + uy * k)
    return F(f"M{p2[0]:.2f} {p2[1]:.2f} A{r} {r} 0 0 0 {p1[0]:.2f} {p1[1]:.2f} "
             f"Q{q1[0]:.2f} {q1[1]:.2f} {tx:.2f} {ty:.2f} Q{q2[0]:.2f} {q2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f} Z")


def ell(cx, cy, rx, ry, deg):
    a = math.radians(deg)
    return cx + rx * math.cos(a), cy + ry * math.sin(a)


# ---------- lowercase wordmark (centre-line geometry, baseline 0, x-height 100) ----------
def s_glyph(cx=36, top=100, rt=33, rb=36):
    ry = top / 4
    x0, y0 = ell(cx, -3 * ry, rt, ry, -38)
    x1, y1 = ell(cx, -ry, rb, ry, 142)
    return S(f"M{x0:.2f} {y0:.2f} A{rt} {ry} 0 1 0 {cx} {-2*ry} A{rb} {ry} 0 1 1 {x1:.2f} {y1:.2f}")


GRAIN = (46, 25)  # i-dot rice grain: length, width


def lower(ch, swash_to=None):
    if ch == "t":
        return S("M22 -138 V-34 A34 34 0 0 0 56 0") + S("M0 -100 H50"), 0, 56
    if ch == "r":
        return S("M0 0 V-100") + S("M0 -52 A48 48 0 0 1 48 -100 H56"), 0, 56
    if ch == "i":
        return S("M0 0 V-100") + vesica(0, -148, *GRAIN, 90), 0, 0
    if ch == "y":
        bowl = S("M0 -100 V-50 A50 50 0 0 0 100 -50")
        if swash_to:  # descender turns right and runs under the rest of the name
            tail = S(f"M100 -100 V34 A30 30 0 0 0 130 64 H{swash_to}")
        else:
            tail = S("M100 -100 V0 A44 44 0 0 1 56 44 H38")
        return bowl + tail, 0, 100
    if ch == "n":
        return S("M0 0 V-100") + S("M0 -50 A50 50 0 0 1 100 -50 V0"), 0, 100
    if ch == "s":
        return s_glyph(), 0, 72
    raise KeyError(ch)


def a_glyph():
    ring = f'<circle cx="50" cy="-50" r="50" fill="none" stroke="#000" stroke-width="{W}"/>'
    return ring + S("M100 -100 V0"), 0, 100


GAP = {"tr": 20, "ri": 24, "iy": 24, "ya": 16, "aa": 16, "an": 22, "ns": 18}


def wordmark(word="triyaans", swash=False):
    """Returns (pathops.Path, xmax) — baseline at y=0, left ink edge at x=0."""
    parts, x, prev, xs = [], W / 2, None, {}
    for ch in word:
        g, xmin, xmax = a_glyph() if ch == "a" else lower(ch)
        if prev:
            x += GAP[prev + ch] + W
        xs[ch] = x - xmin
        parts.append((ch, g, x - xmin))
        x += xmax - xmin
        prev = ch
    if swash:
        end = x - xs["y"]
        parts = [(c, (lower("y", swash_to=end)[0] if c == "y" else g), ox) for c, g, ox in parts]
    snippet = "".join(G(g, f"translate({ox:.2f} 0)") for _, g, ox in parts)
    return flat(snippet), x + W / 2


# ---------- uppercase monoline caps for the seal (cap height 100) ----------
def upper(ch):
    t60 = math.tan(math.radians(60))
    if ch == "T":
        return S("M0 -100 H64") + S("M32 -100 V0"), 64
    if ch == "R":
        return S("M0 0 V-100 H26 A26 26 0 0 1 26 -48 H0") + S(f"M26 -48 L{26 + 48 / t60:.2f} 0"), 54
    if ch == "I":
        return S("M0 0 V-100"), 0
    if ch == "Y":
        dx = 52 / t60
        return S(f"M0 -100 L{dx:.2f} -48 L{2 * dx:.2f} -100") + S(f"M{dx:.2f} -48 V0"), 2 * dx
    if ch == "A":
        return S("M0 0 L40 -100 L80 0") + S("M14 -35 H66"), 80
    if ch == "N":
        dx = 100 / t60
        return S(f"M0 0 V-100 L{dx:.2f} 0 V-100"), dx
    if ch == "S":
        return G(s_glyph(32, 100, 30, 33), "translate(-4 0)"), 62
    if ch == "O":
        return f'<circle cx="50" cy="-50" r="51" fill="none" stroke="#000" stroke-width="{W}"/>', 100
    if ch == "U":
        return S("M0 -100 V-38 A36 36 0 0 0 72 -38 V-100"), 72
    if ch == "H":
        return S("M0 0 V-100 M64 0 V-100 M0 -50 H64"), 64
    if ch == "D":
        return S("M0 0 V-100 H18 A50 50 0 0 1 18 0 Z"), 68
    if ch == " ":
        return "", 30
    raise KeyError(ch)


def arc_text(text, cx, cy, rb, scale, top=True, track=34):
    items = [upper(c) for c in text]
    widths = [(w + W + track) for _, w in items]
    total = sum(widths) - track
    sweep = total * scale / rb
    out = []
    pos = 0
    for (g, w), adv in zip(items, widths):
        mid = (pos + (w + W) / 2) * scale / rb
        theta = (-math.pi / 2 - sweep / 2 + mid) if top else (math.pi / 2 + sweep / 2 - mid)
        x, y = cx + rb * math.cos(theta), cy + rb * math.sin(theta)
        rot = math.degrees(theta) + (90 if top else -90)
        if g:
            out.append(G(g, f"translate({x:.2f} {y:.2f}) rotate({rot:.2f}) scale({scale}) "
                            f"translate({-(w) / 2:.2f} 0)"))
        pos += adv
    return "".join(out)


# ---------- symbols (256 x 256, black) ----------
def sym_tiffin():
    """A — Three-Tier Tiffin: the stacked South Indian tiffin carrier — three tiers, 'tri', takeaway-ready."""
    tiers = "".join(F(f"M64 {y} H192 A16 16 0 0 1 208 {y + 16} V{y + 28} A16 16 0 0 1 192 {y + 44} "
                      f"H64 A16 16 0 0 1 48 {y + 28} V{y + 16} A16 16 0 0 1 64 {y} Z")
                    for y in (96, 150, 204))
    lid = F("M88 96 A40 14 0 0 1 168 96 Z")
    handle = S("M72 230 V50 H184 V230", 14) + S("M108 50 H148", 26)
    return art(G(tiers + lid + handle, "translate(0 -10)"))


def sym_tumbler():
    """B — Tumbler T: the filter-coffee tumbler standing in its davara is cut as a T."""
    disc = C(128, 128, 116)
    t_lip = F("M68 52 H188 A14 14 0 0 1 188 80 H68 A14 14 0 0 1 68 52 Z")
    body = F("M90 76 H166 L154 166 Q153 172 147 172 H109 Q103 172 102 166 Z")
    rim = F("M0 184 H256 V198 H0 Z")
    return art(disc, t_lip + body + rim)


def sym_curry_t():
    """C — Curry-Leaf T: three curry leaflets make the T."""
    return flat(leaflet(122, 84, 98, 50, 180) + leaflet(134, 84, 98, 50, 0) +
                leaflet(128, 100, 128, 52, 90))


def sym_idli():
    """F — Happy Idli: a geometric idli savouring the smell; steam curl as its tuft."""
    body = F("M28 168 C28 110 72 76 128 76 C184 76 228 110 228 168 "
             "Q228 204 192 204 H64 Q28 204 28 168 Z")
    tuft = S("M128 60 C116 48 116 36 128 26 C140 16 140 6 130 -2", 14)
    face = (S("M80 138 A16 16 0 0 1 112 138", 13) + S("M144 138 A16 16 0 0 1 176 138", 13) +
            S("M108 166 A24 24 0 0 0 148 166", 13))
    return art(G(body + tuft, "translate(0 22)"), G(face, "translate(0 22)"))


def sym_gopuram():
    """G — Idli Gopuram: 4-3-2-1 idli domes stack into a gopuram / tiffin tier rhythm."""
    w, h, gx, gy = 40, 26, 6, 8
    parts = []
    for row, n in enumerate([5, 4, 3, 2, 1]):
        y0 = 214 - row * (h + gy)
        x0 = 128 - (n * w + (n - 1) * gx) / 2
        for i in range(n):
            x = x0 + i * (w + gx)
            parts.append(F(f"M{x} {y0} A{w / 2} {h} 0 0 1 {x + w} {y0} Z"))
    parts.append(vesica(128, 32, 32, 18, 90))  # kalasam finial = rice grain
    return flat("".join(parts))


ARCH = "M28 84 A56 56 0 0 1 84 28 H228 V172 A56 56 0 0 1 172 228 H84 A56 56 0 0 1 28 172 Z"


def sym_arch(inner="grain"):
    """H — Leaf-Tile System: a leaf-cornered tile holding a swappable negative glyph."""
    if inner == "grain":
        neg = vesica(128, 128, 132, 64, -45)
    elif inner == "tumbler":
        neg = (F("M80 70 H176 A12 12 0 0 1 176 94 H80 A12 12 0 0 1 80 70 Z") +
               F("M96 90 H160 L150 170 H106 Z") + F("M68 180 H188 V192 H68 Z"))
    elif inner == "laddu":
        neg = C(128, 128, 50)
    elif inner == "masala":
        neg = (vesica(128, 84, 64, 34, -90) + vesica(90, 156, 64, 34, -30) + vesica(166, 156, 64, 34, 30))
    return art(F(ARCH), neg)


def sym_seal():
    """E — Thali Seal: fluted brass-plate rim, name on the band, curry-leaf T at the centre."""
    n = 36
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n
        r = 126 if i % 2 == 0 else 120
        pts.append(f"{128 + r * math.cos(a):.2f},{128 + r * math.sin(a):.2f}")
    flute = f'<polygon points="{" ".join(pts)}" fill="#000"/>'
    holes = C(128, 128, 114)
    ring = flat(flute)
    ring = pathops.op(ring, flat(holes), pathops.PathOp.DIFFERENCE)
    band = art(C(128, 128, 110), C(128, 128, 106))
    text = flat(arc_text("TRIYAANS", 128, 128, 80, 0.19, top=True, track=40) +
                arc_text("SOUTH INDIAN", 128, 128, 102, 0.17, top=False, track=30))
    dots = flat(vesica(128 - 92, 128, 14, 8, 90) + vesica(128 + 92, 128, 14, 8, 90))
    centre = art(C(128, 128, 66), G(P(sym_curry_t()), "translate(128 128) scale(0.42) translate(-128 -123)"))
    p = pathops.Path()
    for part in (ring, band, text, dots, centre):
        p = pathops.op(p, part, pathops.PathOp.UNION)
    return p


def sym_seal_small():
    return art(C(128, 128, 120), G(P(sym_curry_t()), "translate(128 128) scale(0.78) translate(-128 -123)"))


# ---------- lockups ----------
def lockup(sym_path, name, title, wm_scale=0.74, gap=44):
    wm, wmw = wordmark()
    sym = G(P(sym_path), "")
    x = 256 + gap
    base = 128 + 50 * wm_scale  # centre the x-height on the symbol's centre
    body = (f'<g id="symbol">{sym}</g>'
            f'<g id="wordmark">{G(P(wm), f"translate({x} {base:.2f}) scale({wm_scale})")}</g>')
    width = x + wmw * wm_scale + 8
    flat_body = P(flat(body))
    save(name, title, flat_body, f"0 0 {math.ceil(width)} 256")


def stacked(sym_path, name, title, wm_scale=0.6):
    wm, wmw = wordmark()
    width = max(256, wmw * wm_scale + 16)
    sx = (width - 200) / 2
    body = (G(P(sym_path), f"translate({sx:.2f} 0) scale({200 / 256})") +
            G(P(wm), f"translate({(width - wmw * wm_scale) / 2:.2f} 300) scale({wm_scale})"))
    save(name, title, P(flat(body)), f"0 0 {math.ceil(width)} 340")


def main():
    os.makedirs(OUT, exist_ok=True)
    concepts = {
        "a-tiffin": ("Triyaans — A Three-Tier Tiffin", sym_tiffin()),
        "b-tumbler": ("Triyaans — B Tumbler T", sym_tumbler()),
        "c-curry-t": ("Triyaans — C Curry-Leaf T", sym_curry_t()),
        "f-idli": ("Triyaans — F Happy Idli", sym_idli()),
        "g-gopuram": ("Triyaans — G Idli Gopuram", sym_gopuram()),
        "h-tile": ("Triyaans — H Leaf-Tile System", sym_arch("grain")),
        "e-seal": ("Triyaans — E Thali Seal", sym_seal()),
    }
    for key, (title, path) in concepts.items():
        save(f"{key}-symbol.svg", title + " symbol", P(path))
        if key not in ("e-seal", "f-idli"):
            lockup(path, f"{key}-lockup.svg", title + " lockup")
    stacked(concepts["f-idli"][1], "f-idli-lockup.svg", "Triyaans — F Happy Idli stacked lockup")
    save("e-seal-small.svg", "Triyaans — E Thali Seal small-size cut", P(sym_seal_small()))

    # D — bespoke wordmark: the y's descender becomes a serving leaf under the name
    wm, wmw = wordmark(swash=True)
    s = 0.9
    save("d-wordmark.svg", "Triyaans — D Serving-Swash wordmark",
         P(flat(G(P(wm), f"translate(12 160) scale({s})"))), f"0 0 {math.ceil(wmw * s + 24)} 256")
    t_mark = flat(G(lower("t")[0], "translate(78 212) scale(1.4)"))
    save("d-favicon.svg", "Triyaans — D t small-size cut", P(t_mark))

    # H — modular system strip: master + Coffee + Sweets + Express
    strip = "".join(G(P(sym_arch(k)), f"translate({i * 288} 0)")
                    for i, k in enumerate(["grain", "tumbler", "laddu", "masala"]))
    save("h-tile-system.svg", "Triyaans — H Leaf-Tile System (master, coffee, sweets, masala)",
         P(flat(strip)), f"0 0 {288 * 4 - 32} 256")
    print("ok")


if __name__ == "__main__":
    main()
