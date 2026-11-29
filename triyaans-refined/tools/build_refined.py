#!/usr/bin/env python3
"""Build refined, high-depth vector logos for Triyaans in triyaans-refined/.

All geometry uses closed filled <path> primitives (zero <text>, zero <filter>,
zero <image>, zero strokes, zero transparency hacks). Gradients use explicit
userSpaceOnUse coordinates. Every concept produces:
  - Dimensional flagship symbol/emblem (256x256)
  - Dimensional horizontal lockup (W x 256)
  - 1-color flat master / small-size cut (256x256)
"""
import math
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class PathBuilder:
    def __init__(self, ox=0.0, oy=0.0, s=1.0):
        self.ox = ox
        self.oy = oy
        self.s = s
        self.parts = []

    def _x(self, x):
        return round(self.ox + x * self.s, 2)

    def _y(self, y):
        return round(self.oy + y * self.s, 2)

    def M(self, x, y):
        self.parts.append(f"M{self._x(x):g} {self._y(y):g}")
        return self

    def L(self, x, y):
        self.parts.append(f"L{self._x(x):g} {self._y(y):g}")
        return self

    def H(self, x):
        self.parts.append(f"H{self._x(x):g}")
        return self

    def V(self, y):
        self.parts.append(f"V{self._y(y):g}")
        return self

    def C(self, x1, y1, x2, y2, x, y):
        self.parts.append(
            f"C{self._x(x1):g} {self._y(y1):g} {self._x(x2):g} {self._y(y2):g} {self._x(x):g} {self._y(y):g}"
        )
        return self

    def Q(self, x1, y1, x, y):
        self.parts.append(f"Q{self._x(x1):g} {self._y(y1):g} {self._x(x):g} {self._y(y):g}")
        return self

    def A(self, rx, ry, rot, large, sweep, x, y):
        self.parts.append(
            f"A{round(rx * self.s, 2):g} {round(ry * self.s, 2):g} {rot} {large} {sweep} {self._x(x):g} {self._y(y):g}"
        )
        return self

    def Z(self):
        self.parts.append("Z")
        return self

    def d(self):
        return "".join(self.parts)


def circle_path(cx, cy, r, cw=True):
    """Exact circle via two 180-deg arcs."""
    sw = 1 if cw else 0
    xl, xr = round(cx - r, 2), round(cx + r, 2)
    cy = round(cy, 2)
    r = round(r, 2)
    return f"M{xl:g} {cy:g} A{r:g} {r:g} 0 1 {sw} {xr:g} {cy:g} A{r:g} {r:g} 0 1 {sw} {xl:g} {cy:g} Z"


def ring_path(cx, cy, r_out, r_in):
    """True hollow ring via evenodd outer+inner circles."""
    return f"{circle_path(cx, cy, r_out, True)} {circle_path(cx, cy, r_in, False)}"


def crescent_edge(cx, cy, r, dx=2.0, dy=2.5):
    """Subtle bottom-right 3D coin thickness crescent tucked behind main rim (centered overall)."""
    return f"{circle_path(cx + dx, cy + dy, r, True)}"


def sparkle_path(cx, cy, r_out=8.0, r_in=2.4):
    return (
        f"M{cx:g} {cy - r_out:g} "
        f"Q{cx + r_in:g} {cy - r_in:g} {cx + r_out:g} {cy:g} "
        f"Q{cx + r_in:g} {cy + r_in:g} {cx:g} {cy + r_out:g} "
        f"Q{cx - r_in:g} {cy + r_in:g} {cx - r_out:g} {cy:g} "
        f"Q{cx - r_in:g} {cy - r_in:g} {cx:g} {cy - r_out:g} Z"
    )


def chettinad_ring_path(cx, cy, r_peak, r_val, r_in, lobes=8):
    """8-fold Chettinad lotus-octagon collar around a circular inner void."""
    pts = []
    n = lobes * 2
    for k in range(n):
        ang = math.radians(k * (360.0 / n) - 90.0)
        r = r_peak if k % 2 == 0 else r_val
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    out = [f"M{pts[-1][0]:.2f} {pts[-1][1]:.2f}"]
    for k in range(0, n, 2):
        pk = pts[k]
        nv = pts[(k + 1) % n]
        out.append(f"Q{pk[0]:.2f} {pk[1]:.2f} {nv[0]:.2f} {nv[1]:.2f}")
    out.append("Z")
    out.append(circle_path(cx, cy, r_in, False))
    return " ".join(out)


def xform_cmds(cmds, ox, oy, sx, sy=None, angle_deg=0.0):
    if sy is None:
        sy = sx
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def pt(x, y):
        xr, yr = x * sx, (y - 50.0) * sy
        rx = xr * ca - yr * sa + ox
        ry = xr * sa + yr * ca + oy
        return round(rx, 2), round(ry, 2)

    out = []
    for item in cmds:
        c = item[0]
        if c == "Z":
            out.append("Z")
        elif c in ("M", "L"):
            x, y = pt(*item[1])
            out.append(f"{c}{x:g} {y:g}")
        elif c == "C":
            p1, p2, p3 = pt(*item[1]), pt(*item[2]), pt(*item[3])
            out.append(f"C{p1[0]:g} {p1[1]:g} {p2[0]:g} {p2[1]:g} {p3[0]:g} {p3[1]:g}")
    return "".join(out)


# ==============================================================================
# CUSTOM VECTOR TYPOGRAPHY (0..100 height, centered at x=0, exact 60/75/90 deg)
# ==============================================================================
def _glyph_cmds():
    st = 16.5
    ht = 14.0
    tan60 = math.tan(math.radians(60))
    tan75 = math.tan(math.radians(75))

    # T: architectural exact-75 bevel tips
    w_T = 70.0
    hw_T = w_T / 2
    dx75 = round(ht / tan75, 2)
    g_T = [
        ("M", (-hw_T, 0)), ("L", (hw_T, 0)), ("L", (hw_T - dx75, ht)),
        ("L", (st / 2, ht)), ("L", (st / 2, 100)), ("L", (-st / 2, 100)),
        ("L", (-st / 2, ht)), ("L", (-hw_T + dx75, ht)), ("Z",),
    ]

    # R: smooth bowl + exact 60 deg diagonal leg
    w_R = 72.0
    hw_R = w_R / 2
    bowl_b = 56.0
    leg_top_y = 51.0
    leg_bot_r = hw_R
    leg_bot_l = hw_R - 19.0
    leg_top_r = round(leg_bot_r - (100.0 - leg_top_y) / tan60, 2)
    leg_top_l = round(leg_bot_l - (100.0 - bowl_b) / tan60, 2)
    g_R = [
        ("M", (-hw_R, 0)), ("L", (4, 0)),
        ("C", (24, 0), (hw_R, 11), (hw_R, 28)),
        ("C", (hw_R, 41), (hw_R - 7, 50), (leg_top_r, leg_top_y)),
        ("L", (leg_bot_r, 100)), ("L", (leg_bot_l, 100)),
        ("L", (leg_top_l, bowl_b)), ("L", (-hw_R + st, bowl_b)),
        ("L", (-hw_R + st, 100)), ("L", (-hw_R, 100)), ("Z",),
        ("M", (-hw_R + st, ht)), ("L", (-hw_R + st, bowl_b - ht)), ("L", (2, bowl_b - ht)),
        ("C", (15, bowl_b - ht), (hw_R - st, 38), (hw_R - st, 28)),
        ("C", (hw_R - st, 18), (15, ht), (2, ht)), ("Z",),
    ]

    # I
    w_I = 22.0
    g_I = [("M", (-st / 2, 0)), ("L", (st / 2, 0)), ("L", (st / 2, 100)), ("L", (-st / 2, 100)), ("Z",)]

    # Y: exact 60 deg upper arms
    v_in_dy = 45.0
    v_in_dx = round(v_in_dy / tan60, 2)
    out_dx = round(56.0 / tan60, 2)
    w_Y = round(2 * out_dx + st, 2)
    g_Y = [
        ("M", (-w_Y / 2, 0)), ("L", (-v_in_dx, 0)), ("L", (0, v_in_dy)),
        ("L", (v_in_dx, 0)), ("L", (w_Y / 2, 0)), ("L", (st / 2, 56)),
        ("L", (st / 2, 100)), ("L", (-st / 2, 100)), ("L", (-st / 2, 56)), ("Z",),
    ]

    # A: exact 75 deg outer & inner slopes, generous open counter so never fails tiny-detail at small scales
    slope_dx = round(100.0 / tan75, 2)
    apex_w = 21.0
    w_A = round(apex_w + 2 * slope_dx, 2)
    hw_A = w_A / 2
    dx_in = round(st / math.sin(math.radians(75)), 2)
    in_bl, in_br = -hw_A + dx_in, hw_A - dx_in
    bar_t, bar_b = 65.0, 65.0 + ht
    y_in_top = round(100.0 - in_br * tan75, 2)
    y_ceil = max(ht + 4.0, y_in_top)
    in_top_dx = round((100.0 - y_ceil) / tan75, 2)
    in_bar_dx = round((100.0 - bar_t) / tan75, 2)
    in_bot_dx = round((100.0 - bar_b) / tan75, 2)
    g_A = [
        ("M", (-apex_w / 2, 0)), ("L", (apex_w / 2, 0)), ("L", (hw_A, 100)),
        ("L", (in_br, 100)), ("L", (in_br - in_bot_dx, bar_b)),
        ("L", (in_bl + in_bot_dx, bar_b)), ("L", (in_bl, 100)), ("L", (-hw_A, 100)), ("Z",),
        ("M", (in_bl + in_top_dx, y_ceil)), ("L", (in_bl + in_bar_dx, bar_t)),
        ("L", (in_br - in_bar_dx, bar_t)), ("L", (in_br - in_top_dx, y_ceil)), ("Z",),
    ]

    # N: exact 60 deg diagonal
    st_n = 15.5
    notch_h = 72.0
    diag_dx = round(notch_h / tan60, 2)
    w_N = round(2 * st_n + diag_dx + 6.0, 2)
    hw_N = w_N / 2
    x_in_l, x_in_r = -hw_N + st_n, hw_N - st_n
    g_N = [
        ("M", (-hw_N, 0)), ("L", (round(x_in_r - diag_dx, 2), 0)),
        ("L", (x_in_r, notch_h)), ("L", (x_in_r, 0)), ("L", (hw_N, 0)),
        ("L", (hw_N, 100)), ("L", (round(x_in_l + diag_dx, 2), 100)),
        ("L", (x_in_l, round(100 - notch_h, 2))), ("L", (x_in_l, 100)), ("L", (-hw_N, 100)), ("Z",),
    ]

    # S
    w_S = 66.0
    hw_S = w_S / 2
    g_S = [
        ("M", (-hw_S + 3, 72)), ("L", (-hw_S + 19, 68)),
        ("C", (-hw_S + 22, 81), (-10, 88), (2, 88)),
        ("C", (14, 88), (20, 82), (20, 74)),
        ("C", (20, 65), (13, 60), (-4, 55)),
        ("C", (-23, 49), (-hw_S + 4, 40), (-hw_S + 4, 25)),
        ("C", (-hw_S + 4, 8), (-16, -2), (2, -2)),
        ("C", (20, -2), (31, 6), (34, 22)),
        ("L", (18, 26)),
        ("C", (15, 16), (9, 12), (2, 12)),
        ("C", (-9, 12), (-15, 17), (-15, 25)),
        ("C", (-15, 33), (-9, 37), (8, 42)),
        ("C", (27, 48), (hw_S - 1, 57), (hw_S - 1, 73)),
        ("C", (hw_S - 1, 91), (22, 102), (1, 102)),
        ("C", (-19, 102), (-32, 92), (-hw_S + 3, 72)), ("Z",),
    ]

    # O
    w_O = 78.0
    hw_O = w_O / 2
    g_O = [
        ("M", (0, -2)), ("C", (24, -2), (hw_O, 18), (hw_O, 50)),
        ("C", (hw_O, 82), (24, 102), (0, 102)),
        ("C", (-24, 102), (-hw_O, 82), (-hw_O, 50)),
        ("C", (-hw_O, 18), (-24, -2), (0, -2)), ("Z",),
        ("M", (0, 12)), ("C", (-15, 12), (-hw_O + st, 26), (-hw_O + st, 50)),
        ("C", (-hw_O + st, 74), (-15, 88), (0, 88)),
        ("C", (15, 88), (hw_O - st, 74), (hw_O - st, 50)),
        ("C", (hw_O - st, 26), (15, 12), (0, 12)), ("Z",),
    ]

    # U
    w_U = 74.0
    hw_U = w_U / 2
    g_U = [
        ("M", (-hw_U, 0)), ("L", (-hw_U + st, 0)), ("L", (-hw_U + st, 60)),
        ("C", (-hw_U + st, 79), (-14, 88), (0, 88)),
        ("C", (14, 88), (hw_U - st, 79), (hw_U - st, 60)),
        ("L", (hw_U - st, 0)), ("L", (hw_U, 0)), ("L", (hw_U, 60)),
        ("C", (hw_U, 88), (23, 102), (0, 102)),
        ("C", (-23, 102), (-hw_U, 88), (-hw_U, 60)), ("Z",),
    ]

    # H
    w_H = 74.0
    hw_H = w_H / 2
    g_H = [
        ("M", (-hw_H, 0)), ("L", (-hw_H + st, 0)), ("L", (-hw_H + st, 43)),
        ("L", (hw_H - st, 43)), ("L", (hw_H - st, 0)), ("L", (hw_H, 0)),
        ("L", (hw_H, 100)), ("L", (hw_H - st, 100)), ("L", (hw_H - st, 57)),
        ("L", (-hw_H + st, 57)), ("L", (-hw_H + st, 100)), ("L", (-hw_H, 100)), ("Z",),
    ]

    # D
    w_D = 74.0
    hw_D = w_D / 2
    g_D = [
        ("M", (-hw_D, 0)), ("L", (-3, 0)), ("C", (23, 0), (hw_D, 18), (hw_D, 50)),
        ("C", (hw_D, 82), (23, 100), (-3, 100)), ("L", (-hw_D, 100)), ("Z",),
        ("M", (-hw_D + st, ht)), ("L", (-hw_D + st, 100 - ht)), ("L", (-4, 100 - ht)),
        ("C", (13, 100 - ht), (hw_D - st, 73), (hw_D - st, 50)),
        ("C", (hw_D - st, 27), (13, ht), (-4, ht)), ("Z",),
    ]

    return {
        "T": (w_T, g_T), "R": (w_R, g_R), "I": (w_I, g_I), "Y": (w_Y, g_Y),
        "A": (w_A, g_A), "N": (w_N, g_N), "S": (w_S, g_S), "O": (w_O, g_O),
        "U": (w_U, g_U), "H": (w_H, g_H), "D": (w_D, g_D),
    }


GLYPHS = _glyph_cmds()
KERNS = {
    ("T", "R"): -2.0, ("R", "I"): 1.0, ("I", "Y"): -2.0, ("Y", "A"): -11.0,
    ("A", "A"): 0.0, ("A", "N"): -1.0, ("N", "S"): 1.0,
    ("S", "O"): -1.0, ("O", "U"): 0.0, ("U", "T"): -2.0, ("T", "H"): 1.0,
    ("I", "N"): 2.0, ("N", "D"): 1.0, ("D", "I"): 1.0, ("I", "A"): 0.0,
}


def build_caps_line(text, cx, cy_mid, scale, tracking=14.0):
    space_w = max(56.0, 44.0 + tracking * 1.1)
    total_u = 0.0
    for i, ch in enumerate(text):
        if ch == " ":
            total_u += space_w
            continue
        total_u += GLYPHS[ch][0]
        if i + 1 < len(text) and text[i + 1] != " ":
            total_u += tracking + KERNS.get((ch, text[i + 1]), 0.0)

    x_start = cx - (total_u * scale) / 2.0
    cur_u = 0.0
    parts = []
    for i, ch in enumerate(text):
        if ch == " ":
            cur_u += space_w
            continue
        w_ch, cmds = GLYPHS[ch]
        lx = x_start + (cur_u + w_ch / 2.0) * scale
        parts.append(xform_cmds(cmds, lx, cy_mid, scale))
        cur_u += w_ch
        if i + 1 < len(text) and text[i + 1] != " ":
            cur_u += tracking + KERNS.get((ch, text[i + 1]), 0.0)
    return " ".join(parts), round(total_u * scale, 2)


def build_caps_arc(text, cx, cy, r_mid, scale, tracking=18.0, top=True):
    space_w = max(62.0, 48.0 + tracking * 1.1)
    advs = []
    for i, ch in enumerate(text):
        if ch == " ":
            advs.append((None, space_w * scale))
            continue
        w_ch = GLYPHS[ch][0]
        advs.append((ch, w_ch * scale))
        if i + 1 < len(text) and text[i + 1] != " ":
            gap = (tracking + KERNS.get((ch, text[i + 1]), 0.0)) * scale
            advs.append((None, gap))

    total_arc = sum(w for _, w in advs)
    total_deg = math.degrees(total_arc / r_mid)
    cur_arc = -total_arc / 2.0
    parts = []
    for item_ch, w_px in advs:
        mid_arc = cur_arc + w_px / 2.0
        ang_offset = math.degrees(mid_arc / r_mid)
        if item_ch is not None:
            if top:
                ang_pos = -90.0 + ang_offset
                rot = ang_offset
            else:
                ang_pos = 90.0 - ang_offset
                rot = -ang_offset
            rad = math.radians(ang_pos)
            px = cx + r_mid * math.cos(rad)
            py = cy + r_mid * math.sin(rad)
            parts.append(xform_cmds(GLYPHS[item_ch][1], px, py, scale, scale, rot))
        cur_arc += w_px
    return " ".join(parts), round(total_deg, 1)


# ==============================================================================
# DIRECTION A: EMERALD & BRUSHED BRASS URULI MEDALLION
# ==============================================================================
def _faceted_petal(cx, base_y, tip_y, hw, ang_deg=0.0, piv=(128.0, 118.0), dx_sh=0.0, dy_sh=0.0):
    mid_y = tip_y + (base_y - tip_y) * 0.60
    h = base_y - tip_y
    pts_l = [(cx, tip_y), (cx - hw * 0.94, tip_y + h * 0.35), (cx - hw * 1.12, mid_y), (cx, base_y)]
    pts_r = [(cx, tip_y), (cx + hw * 0.94, tip_y + h * 0.35), (cx + hw * 1.12, mid_y), (cx, base_y)]
    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def xf(pt):
        dx, dy = pt[0] - piv[0], pt[1] - piv[1]
        return round(piv[0] + dx * ca - dy * sa + dx_sh, 2), round(piv[1] + dx * sa + dy * ca + dy_sh, 2)

    t_l = [xf(p) for p in pts_l]
    t_r = [xf(p) for p in pts_r]
    full = (
        f"M{t_r[0][0]:g} {t_r[0][1]:g} "
        f"C{t_r[1][0]:g} {t_r[1][1]:g} {t_r[2][0]:g} {t_r[2][1]:g} {t_r[3][0]:g} {t_r[3][1]:g} "
        f"C{t_l[2][0]:g} {t_l[2][1]:g} {t_l[1][0]:g} {t_l[1][1]:g} {t_l[0][0]:g} {t_l[0][1]:g} Z"
    )
    left = (
        f"M{t_l[0][0]:g} {t_l[0][1]:g} L{t_l[3][0]:g} {t_l[3][1]:g} "
        f"C{t_l[2][0]:g} {t_l[2][1]:g} {t_l[1][0]:g} {t_l[1][1]:g} {t_l[0][0]:g} {t_l[0][1]:g} Z"
    )
    right = (
        f"M{t_r[0][0]:g} {t_r[0][1]:g} "
        f"C{t_r[1][0]:g} {t_r[1][1]:g} {t_r[2][0]:g} {t_r[2][1]:g} {t_r[3][0]:g} {t_r[3][1]:g} Z"
    )
    return full, left, right


def _scale_d(d, cx, cy, s, dx=0.0, dy=0.0):
    if s == 1.0 and cx == 128.0 and cy == 128.0 and dx == 0.0 and dy == 0.0:
        return d
    toks = re.findall(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)", d)
    out, i, cmd = [], 0, None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t; out.append(t); i += 1
            if cmd in "Zz":
                continue
        if cmd in ("M", "L"):
            out.append(f"{cx + (float(toks[i]) - 128) * s + dx:.2f} {cy + (float(toks[i+1]) - 128) * s + dy:.2f}")
            i += 2
        elif cmd == "C":
            pts = [f"{cx + (float(toks[i+2*k]) - 128) * s + dx:.2f} {cy + (float(toks[i+2*k+1]) - 128) * s + dy:.2f}" for k in range(3)]
            out.append(" ".join(pts)); i += 6
        else:
            i += 1
    return " ".join(out)


def _build_uruli_core(cx=128.0, cy=128.0, s=1.0, dx=0.0, dy=0.0):
    def P():
        return PathBuilder(cx - 128.0 * s + dx, cy - 128.0 * s + dy, s)

    rim_full = (
        P().M(87, 130).H(169).C(174, 130, 177, 132.5, 177, 135.5)
        .C(177, 138.5, 174, 141, 169, 141).C(166, 141, 163.5, 139.5, 162, 138.5)
        .H(94).C(92.5, 139.5, 90, 141, 87, 141)
        .C(82, 141, 79, 138.5, 79, 135.5).C(79, 132.5, 82, 130, 87, 130).Z().d()
    )
    rim_hi = (
        P().M(88, 131.2).H(168).C(171.5, 131.2, 174, 132.5, 174.5, 134)
        .H(81.5).C(82, 132.5, 84.5, 131.2, 88, 131.2).Z().d()
    )
    bowl_full = (
        P().M(92, 144).H(164)
        .C(164, 162, 153, 172, 144, 174.5).L(145.5, 178).C(146, 179.5, 144.8, 180.5, 143, 180.5)
        .H(113).C(111.2, 180.5, 110, 179.5, 110.5, 178).L(112, 174.5)
        .C(103, 172, 92, 162, 92, 144).Z().d()
    )
    bowl_shade = (
        P().M(132, 144).H(164)
        .C(164, 162, 153, 172, 144, 174.5).L(145.5, 178).C(146, 179.5, 144.8, 180.5, 143, 180.5)
        .H(126).C(140, 174, 148, 160, 149, 144).H(132).Z().d()
    )
    bowl_hi = (
        P().M(96, 147).H(110).C(109, 160, 113, 169, 119, 173)
        .C(107, 170, 97, 161, 96, 147).Z().d()
    )

    pc = _faceted_petal(128.0, 121.0, 82.0, 8.8, 0.0)
    pl = _faceted_petal(128.0, 121.0, 89.0, 7.6, -31.0, (128.0, 118.0), -7.5, 1.5)
    pr = _faceted_petal(128.0, 121.0, 89.0, 7.6, 31.0, (128.0, 118.0), 7.5, 1.5)

    return {
        "full": f"{rim_full} {bowl_full} {_scale_d(f'{pc[0]} {pl[0]} {pr[0]}', cx, cy, s, dx, dy)}",
        "lit": f"{rim_hi} {bowl_hi} {_scale_d(f'{pc[1]} {pl[1]} {pr[1]}', cx, cy, s, dx, dy)}",
        "shade": f"{bowl_shade} {_scale_d(f'{pc[2]} {pl[2]} {pr[2]}', cx, cy, s, dx, dy)}",
    }


def build_concept_a_symbol():
    """Emerald & Brushed Brass Uruli Medallion (256x256, centered cleanly, crisp inner ring)."""
    cx, cy = 128.0, 128.0
    # Clean chamfered coin rim without muddy outer border stroke; subtle bottom-right bevel thickness
    coin_thickness = circle_path(cx + 1.8, cy + 2.2, 112.0)
    outer_bevel = circle_path(cx, cy, 112.0)
    inner_bevel = circle_path(cx, cy, 100.5)
    enamel_pool = circle_path(cx, cy, 94.5)

    # Crisp pure geometric inner brass ring (r=57.0..59.5) + generous breathing room for uruli inside!
    inner_ring = ring_path(cx, cy, 59.5, 56.8)
    inner_ring_sh = ring_path(cx + 1.4, cy + 1.8, 59.5, 56.8)

    # Top & bottom curved brass lettering (SOUTH INDIAN scaled up to 0.165 so zero tiny-detail!)
    top_fg, _ = build_caps_arc("TRIYAANS", cx, cy, 77.5, 0.215, tracking=19.0, top=True)
    top_sh, _ = build_caps_arc("TRIYAANS", cx + 1.4, cy + 1.8, 77.5, 0.215, tracking=19.0, top=True)
    bot_fg, _ = build_caps_arc("SOUTH INDIAN", cx, cy, 76.5, 0.165, tracking=18.0, top=False)
    bot_sh, _ = build_caps_arc("SOUTH INDIAN", cx + 1.4, cy + 1.8, 76.5, 0.165, tracking=18.0, top=False)

    star_l = sparkle_path(51.0, cy, 8.0, 2.5)
    star_r = sparkle_path(205.0, cy, 8.0, 2.5)
    star_l_sh = sparkle_path(52.4, cy + 1.8, 8.0, 2.5)
    star_r_sh = sparkle_path(206.4, cy + 1.8, 8.0, 2.5)

    # Uruli scaled cleanly to 0.94 and raised slightly (-3.0) so top petals & bottom foot sit symmetrically inside r=56.8!
    core_fg = _build_uruli_core(cx, cy - 3.0, s=0.94)
    core_sh = _build_uruli_core(cx + 1.4, cy - 1.2, s=0.94)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title">
  <title id="title">Triyaans — Emerald and Brass Uruli Medallion</title>
  <defs>
    <linearGradient id="a_gold_out" gradientUnits="userSpaceOnUse" x1="34" y1="34" x2="222" y2="222">
      <stop offset="0%" stop-color="#FFF7C8"/>
      <stop offset="28%" stop-color="#E4A632"/>
      <stop offset="56%" stop-color="#7D4E07"/>
      <stop offset="82%" stop-color="#F6CC56"/>
      <stop offset="100%" stop-color="#5E3803"/>
    </linearGradient>
    <linearGradient id="a_gold_in" gradientUnits="userSpaceOnUse" x1="34" y1="34" x2="222" y2="222">
      <stop offset="0%" stop-color="#593503"/>
      <stop offset="52%" stop-color="#BD821C"/>
      <stop offset="100%" stop-color="#FFF1AE"/>
    </linearGradient>
    <radialGradient id="a_enamel" gradientUnits="userSpaceOnUse" cx="102" cy="94" r="126">
      <stop offset="0%" stop-color="#1D7049"/>
      <stop offset="62%" stop-color="#0C3824"/>
      <stop offset="100%" stop-color="#051D12"/>
    </radialGradient>
    <linearGradient id="a_emboss" gradientUnits="userSpaceOnUse" x1="70" y1="54" x2="190" y2="200">
      <stop offset="0%" stop-color="#FFF7CE"/>
      <stop offset="48%" stop-color="#EDC04C"/>
      <stop offset="100%" stop-color="#A16812"/>
    </linearGradient>
    <linearGradient id="a_lit" gradientUnits="userSpaceOnUse" x1="88" y1="78" x2="150" y2="170">
      <stop offset="0%" stop-color="#FFFCE2"/>
      <stop offset="100%" stop-color="#F6CE5E"/>
    </linearGradient>
    <linearGradient id="a_shade" gradientUnits="userSpaceOnUse" x1="120" y1="90" x2="176" y2="180">
      <stop offset="0%" stop-color="#D49222"/>
      <stop offset="100%" stop-color="#7D4B06"/>
    </linearGradient>
  </defs>
  <g id="symbol">
    <path fill="#452903" d="{coin_thickness}"/>
    <path fill="url(#a_gold_out)" d="{outer_bevel}"/>
    <path fill="url(#a_gold_in)" d="{inner_bevel}"/>
    <path fill="url(#a_enamel)" d="{enamel_pool}"/>
    <path fill="#03120B" fill-rule="evenodd" d="{inner_ring_sh} {top_sh} {bot_sh} {star_l_sh} {star_r_sh} {core_sh['full']}"/>
    <path fill="url(#a_emboss)" fill-rule="evenodd" d="{inner_ring} {top_fg} {bot_fg} {star_l} {star_r}"/>
    <path fill="url(#a_emboss)" d="{core_fg['full']}"/>
    <path fill="url(#a_lit)" d="{core_fg['lit']}"/>
    <path fill="url(#a_shade)" d="{core_fg['shade']}"/>
  </g>
</svg>
"""


def build_concept_a_flat():
    cx, cy = 128.0, 128.0
    ring = chettinad_ring_path(cx, cy, 112.0, 104.0, 84.0, lobes=8)
    core = _build_uruli_core(cx, cy - 2.0, s=1.36)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title">
  <title id="title">Triyaans — Uruli Medallion (One-Color Flat Master)</title>
  <g id="symbol" fill="#111111">
    <path fill-rule="evenodd" d="{ring}"/>
    <path d="{core['full']}"/>
  </g>
</svg>
"""


# ==============================================================================
# DIRECTION B: COPPER & ESPRESSO DAVARA T
# ==============================================================================
def _build_davara_t_shapes(dx=0.0, dy=0.0):
    """Exact 75-deg tapered tumbler-T + curved davara saucer inside expanded inner ring."""
    P = lambda: PathBuilder(dx, dy, 1.0)
    # Flange y=66..88 (x=76..180, rx=9), tapered body y=88..150 (dy=62 -> exact 75 deg dx=16.61!)
    tan75 = math.tan(math.radians(75))
    dy_body = 62.0
    dx_tap = round(dy_body / tan75, 2)  # 16.61
    top_l, top_r = 96.0, 160.0
    bot_l, bot_r = round(top_l + dx_tap, 2), round(top_r - dx_tap, 2)  # 112.61, 143.39

    tumbler_full = (
        P().M(85, 66).H(171).C(177, 66, 181, 70, 181, 76).V(78)
        .C(181, 84, 177, 88, 171, 88).H(top_r).L(bot_r, 150)
        .C(bot_r - 0.5, 154, bot_r - 4, 156, bot_r - 8, 156).H(bot_l + 8)
        .C(bot_l + 4, 156, bot_l + 0.5, 154, bot_l, 150).L(top_l, 88).H(85)
        .C(79, 88, 75, 84, 75, 78).V(76).C(75, 70, 79, 66, 85, 66).Z().d()
    )
    # Smooth warm crema top rim + gentle left cylindrical sheen (avoiding stark vertical white stripe)
    tumbler_lit = (
        P().M(85, 68).H(171).C(175, 68, 177.5, 70, 178.5, 73)
        .H(77.5).C(78.5, 70, 81, 68, 85, 68).Z().d()
        + " " +
        P().M(96, 88).H(116).C(116, 112, 118, 134, 121, 153).H(bot_l + 7)
        .C(bot_l + 3.5, 153, bot_l + 1.5, 151, bot_l, 150).L(96, 88).Z().d()
    )
    tumbler_shade = (
        P().M(138, 88).H(top_r).L(bot_r, 150).C(bot_r - 0.5, 154, bot_r - 4, 156, bot_r - 8, 156)
        .H(134).C(141, 136, 142, 112, 138, 88).Z().d()
    )

    # Davara saucer cradle with generous 12u gap below tumbler (y=168..198)
    davara_full = (
        P().M(70, 168).H(186).C(189, 168, 190, 172, 187, 175)
        .L(180, 178).C(172, 193, 154, 199, 128, 199)
        .C(102, 199, 84, 193, 76, 178).L(69, 175)
        .C(66, 172, 67, 168, 70, 168).Z().d()
    )
    davara_lit = P().M(72, 169.8).H(184).L(181, 173.2).H(75).Z().d()
    davara_shade = (
        P().M(132, 176).H(180).C(172, 192, 154, 199, 128, 199)
        .C(122, 199, 116, 198.5, 111, 197.8).C(126, 193, 134, 185, 132, 176).Z().d()
    )

    return {
        "full": f"{tumbler_full} {davara_full}",
        "lit": f"{tumbler_lit} {davara_lit}",
        "shade": f"{tumbler_shade} {davara_shade}",
    }


def build_concept_b_symbol():
    """Copper & Espresso Davara T Emblem (256x256)."""
    cx, cy = 128.0, 128.0
    coin_thickness = circle_path(cx + 1.8, cy + 2.2, 112.0)
    outer_bevel = circle_path(cx, cy, 112.0)
    inner_bevel = circle_path(cx, cy, 100.5)
    espresso_well = circle_path(cx, cy, 94.5)
    # Expanded inner ring (87.5..85.0) gives clean clearance around T flange corners and davara tips!
    inner_fillet = ring_path(cx, cy, 88.0, 85.4)
    inner_fillet_sh = ring_path(cx + 1.4, cy + 1.8, 88.0, 85.4)

    fg = _build_davara_t_shapes(0.0, 0.0)
    sh = _build_davara_t_shapes(2.0, 2.6)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title">
  <title id="title">Triyaans — Copper and Espresso Davara T Emblem</title>
  <defs>
    <linearGradient id="b_copper_out" gradientUnits="userSpaceOnUse" x1="34" y1="34" x2="222" y2="222">
      <stop offset="0%" stop-color="#FFE8C2"/>
      <stop offset="28%" stop-color="#DF7C26"/>
      <stop offset="56%" stop-color="#6B2706"/>
      <stop offset="82%" stop-color="#ED9B3C"/>
      <stop offset="100%" stop-color="#4A1A03"/>
    </linearGradient>
    <linearGradient id="b_copper_in" gradientUnits="userSpaceOnUse" x1="34" y1="34" x2="222" y2="222">
      <stop offset="0%" stop-color="#4A1B04"/>
      <stop offset="52%" stop-color="#BA621A"/>
      <stop offset="100%" stop-color="#FFE2AE"/>
    </linearGradient>
    <radialGradient id="b_espresso" gradientUnits="userSpaceOnUse" cx="104" cy="92" r="128">
      <stop offset="0%" stop-color="#4E2311"/>
      <stop offset="62%" stop-color="#240D05"/>
      <stop offset="100%" stop-color="#110502"/>
    </radialGradient>
    <linearGradient id="b_crema" gradientUnits="userSpaceOnUse" x1="76" y1="66" x2="184" y2="198">
      <stop offset="0%" stop-color="#FFFBF0"/>
      <stop offset="50%" stop-color="#F4D395"/>
      <stop offset="100%" stop-color="#C8872F"/>
    </linearGradient>
    <linearGradient id="b_lit" gradientUnits="userSpaceOnUse" x1="76" y1="66" x2="156" y2="172">
      <stop offset="0%" stop-color="#FFFDF7"/>
      <stop offset="100%" stop-color="#FCEBC8"/>
    </linearGradient>
    <linearGradient id="b_shade" gradientUnits="userSpaceOnUse" x1="120" y1="88" x2="184" y2="198">
      <stop offset="0%" stop-color="#C97E26"/>
      <stop offset="100%" stop-color="#87420C"/>
    </linearGradient>
  </defs>
  <g id="symbol">
    <path fill="#381302" d="{coin_thickness}"/>
    <path fill="url(#b_copper_out)" d="{outer_bevel}"/>
    <path fill="url(#b_copper_in)" d="{inner_bevel}"/>
    <path fill="url(#b_espresso)" d="{espresso_well}"/>
    <path fill="#0B0301" fill-rule="evenodd" d="{inner_fillet_sh} {sh['full']}"/>
    <path fill="url(#b_copper_out)" fill-rule="evenodd" d="{inner_fillet}"/>
    <path fill="url(#b_crema)" d="{fg['full']}"/>
    <path fill="url(#b_lit)" d="{fg['lit']}"/>
    <path fill="url(#b_shade)" d="{fg['shade']}"/>
  </g>
</svg>
"""


def build_concept_b_flat():
    outer = circle_path(128.0, 128.0, 110.0, True)
    fg = _build_davara_t_shapes(0.0, 0.0)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title">
  <title id="title">Triyaans — Davara T (One-Color Flat Master)</title>
  <g id="symbol" fill="#111111">
    <path fill-rule="evenodd" d="{outer} {fg['full']}"/>
  </g>
</svg>
"""


# ==============================================================================
# DIRECTION C: TERRACOTTA & GOLD MANDAPA CREST
# ==============================================================================
def _mandapa_plaque(inset=0.0, dx=0.0, dy=0.0):
    """Uniform-bevel stepped South Indian architectural crest centered at (128, 128)."""
    t = 18.0 + inset
    b = 238.0 - inset
    l = 26.0 + inset
    r = 230.0 - inset
    cw = max(24.0, 48.0 - inset * 0.85)
    step_y = 48.0 + inset * 0.85
    base_y = 166.0 - inset * 0.40
    # Smooth parallel-tracking base curve so frame thickness stays uniform at bottom tip
    ctrl_y = 205.0 - inset * 0.72
    ctrl_x = 174.0 - inset * 0.45
    ctrl_xl = 82.0 + inset * 0.45
    return (
        PathBuilder(dx, dy, 1.0)
        .M(128 - cw, step_y)
        .C(128 - cw, t + 10, 128 - cw * 0.55, t, 128, t)
        .C(128 + cw * 0.55, t, 128 + cw, t + 10, 128 + cw, step_y)
        .H(r - 16)
        .C(r - 5, step_y, r, step_y + 5, r, step_y + 16)
        .V(base_y)
        .C(r, ctrl_y, ctrl_x, b - 10, 128, b)
        .C(ctrl_xl, b - 10, l, ctrl_y, l, base_y)
        .V(step_y + 16)
        .C(l, step_y + 5, l + 5, step_y, l + 16, step_y)
        .Z().d()
    )


def build_concept_c_symbol():
    """Terracotta & Gold Mandapa Hearth Crest (256x256)."""
    plaque_edge = _mandapa_plaque(0.0, 1.8, 2.2)
    outer_bevel = _mandapa_plaque(0.0)
    inner_bevel = _mandapa_plaque(8.5)
    terracotta_well = _mandapa_plaque(13.5)

    # Stepped sandstone Mandapa colonnade with generous breathing room inside plaque (x=58..198, y=42..152)
    pav_outer = (
        "M58,152 V92 C58,83 63,78 72,78 H95 V64 C95,49 109,40 128,40 "
        "C147,40 161,49 161,64 V78 H184 C193,78 198,83 198,92 V152 Z"
    )
    pav_sh = (
        "M60,154.5 V94.5 C60,85.5 65,80.5 74,80.5 H97 V66.5 C97,51.5 111,42.5 130,42.5 "
        "C149,42.5 163,51.5 163,66.5 V80.5 H186 C195,80.5 200,85.5 200,94.5 V154.5 Z"
    )
    door_c = "M115,152 V102 A13,13 0 0 1 141,102 V152 Z"
    door_l = "M72,152 V114 A9.5,9.5 0 0 1 91,114 V152 Z"
    door_r = "M165,152 V114 A9.5,9.5 0 0 1 184,114 V152 Z"

    # Subtle architectural cornice molding groove + sunlit crown highlight on sandstone facade
    cornice_groove = "M58,89 H198 V93 H58 Z M95,64 H161 V67.5 H95 Z"

    # Recessed dark soffit depth inside arches
    soffit_c = "M115,152 V102 A13,13 0 0 1 141,102 V152 H135.5 V106 A10,10 0 0 0 119.5,106 V152 Z"
    soffit_l = "M72,152 V114 A9.5,9.5 0 0 1 91,114 V152 H86.5 V117 A7.5,7.5 0 0 0 75.5,117 V152 Z"
    soffit_r = "M165,152 V114 A9.5,9.5 0 0 1 184,114 V152 H179.5 V117 A7.5,7.5 0 0 0 168.5,117 V152 Z"

    # Sculpted curved brass thali / hospitality vessel rim below pillars (y=162..208)
    thali_sh = "M59,164.5 Q130,178.5 201,164.5 C195,194.5 166,210.5 130,210.5 C94,210.5 65,194.5 59,164.5 Z"
    thali_fg = "M57,162 Q128,176 199,162 C193,192 164,208 128,208 C92,208 63,192 57,162 Z"
    thali_hi = "M59,163 Q128,176.5 197,163 Q195.5,166.5 193,167.5 Q128,180.5 63,167.5 Q60.5,166.5 59,163 Z"
    thali_shade = "M138,173 Q169,170 199,162 C193,192 164,208 128,208 C122,208 117,207.5 112,206.5 C130,200 140,188 138,173 Z"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title">
  <title id="title">Triyaans — Terracotta and Gold Mandapa Crest</title>
  <defs>
    <linearGradient id="c_gold_out" gradientUnits="userSpaceOnUse" x1="36" y1="24" x2="220" y2="232">
      <stop offset="0%" stop-color="#FFF5C4"/>
      <stop offset="28%" stop-color="#E3A32E"/>
      <stop offset="56%" stop-color="#784407"/>
      <stop offset="82%" stop-color="#F2C249"/>
      <stop offset="100%" stop-color="#572E03"/>
    </linearGradient>
    <linearGradient id="c_gold_in" gradientUnits="userSpaceOnUse" x1="36" y1="24" x2="220" y2="232">
      <stop offset="0%" stop-color="#522603"/>
      <stop offset="52%" stop-color="#B07318"/>
      <stop offset="100%" stop-color="#FFEFA6"/>
    </linearGradient>
    <radialGradient id="c_terra" gradientUnits="userSpaceOnUse" cx="106" cy="96" r="134">
      <stop offset="0%" stop-color="#A62B1E"/>
      <stop offset="60%" stop-color="#6E150E"/>
      <stop offset="100%" stop-color="#3E0906"/>
    </radialGradient>
    <linearGradient id="c_stone" gradientUnits="userSpaceOnUse" x1="58" y1="42" x2="196" y2="152">
      <stop offset="0%" stop-color="#FFFBF2"/>
      <stop offset="60%" stop-color="#F2DFBE"/>
      <stop offset="100%" stop-color="#D7B482"/>
    </linearGradient>
    <linearGradient id="c_hearth" gradientUnits="userSpaceOnUse" x1="128" y1="88" x2="128" y2="152">
      <stop offset="0%" stop-color="#FFE27A"/>
      <stop offset="55%" stop-color="#F29B1B"/>
      <stop offset="100%" stop-color="#C9580A"/>
    </linearGradient>
    <linearGradient id="c_brass" gradientUnits="userSpaceOnUse" x1="64" y1="160" x2="194" y2="208">
      <stop offset="0%" stop-color="#FFF6C4"/>
      <stop offset="48%" stop-color="#EBB944"/>
      <stop offset="100%" stop-color="#9A5C0C"/>
    </linearGradient>
    <linearGradient id="c_thali_hi" gradientUnits="userSpaceOnUse" x1="60" y1="164" x2="196" y2="176">
      <stop offset="0%" stop-color="#FFFDE8"/>
      <stop offset="60%" stop-color="#F7D469"/>
      <stop offset="100%" stop-color="#C98A24"/>
    </linearGradient>
  </defs>
  <g id="symbol">
    <path fill="#401E03" d="{plaque_edge}"/>
    <path fill="url(#c_gold_out)" d="{outer_bevel}"/>
    <path fill="url(#c_gold_in)" d="{inner_bevel}"/>
    <path fill="url(#c_terra)" d="{terracotta_well}"/>
    <path fill="#260504" d="{pav_sh} {thali_sh}"/>
    <path fill="url(#c_hearth)" d="{door_c} {door_l} {door_r}"/>
    <path fill="#450B06" d="{soffit_c} {soffit_l} {soffit_r}"/>
    <path fill="url(#c_stone)" fill-rule="evenodd" d="{pav_outer} {door_c} {door_l} {door_r}"/>
    <path fill="#C9A87C" d="{cornice_groove}"/>
    <path fill="url(#c_brass)" d="{thali_fg}"/>
    <path fill="url(#c_thali_hi)" d="{thali_hi}"/>
    <path fill="#B37010" d="{thali_shade}"/>
  </g>
</svg>
"""


def build_concept_c_flat():
    frame = f"{_mandapa_plaque(2.0)} {_mandapa_plaque(16.0)}"
    pav_outer = (
        "M58,152 V92 C58,83 63,78 72,78 H95 V64 C95,49 109,40 128,40 "
        "C147,40 161,49 161,64 V78 H184 C193,78 198,83 198,92 V152 Z"
    )
    door_c = "M115,152 V102 A13,13 0 0 1 141,102 V152 Z"
    door_l = "M72,152 V114 A9.5,9.5 0 0 1 91,114 V152 Z"
    door_r = "M165,152 V114 A9.5,9.5 0 0 1 184,114 V152 Z"
    thali = "M57,162 Q128,176 199,162 C193,192 164,208 128,208 C92,208 63,192 57,162 Z"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256" role="img" aria-labelledby="title">
  <title id="title">Triyaans — Mandapa Crest (One-Color Flat Master)</title>
  <g id="symbol" fill="#111111">
    <path fill-rule="evenodd" d="{frame}"/>
    <path fill-rule="evenodd" d="{pav_outer} {door_c} {door_l} {door_r}"/>
    <path d="{thali}"/>
  </g>
</svg>
"""


# ==============================================================================
# DIMENSIONAL HORIZONTAL LOCKUPS (W x 256)
# ==============================================================================
def build_lockup(symbol_svg, word_fg_hex, word_sh_hex, accent_hex, sub_hex, title, sym_scale=0.82):
    defs_m = re.search(r"<defs>(.*?)</defs>", symbol_svg, flags=re.S)
    sym_m = re.search(r'<g id="symbol"[^>]*>(.*?)</g>', symbol_svg, flags=re.S)
    defs_inner = defs_m.group(1) if defs_m else ""
    sym_inner = sym_m.group(1) if sym_m else ""

    sym_box = round(256 * sym_scale, 1)
    sym_x = 18.0
    sym_y = round((256.0 - sym_box) / 2.0, 1)

    word_cx_start = sym_x + sym_box + 28.0
    _, w_main = build_caps_line("TRIYAANS", 0.0, 0.0, 0.72, tracking=14.0)
    word_cx = round(word_cx_start + w_main / 2.0, 1)

    d_main_fg, _ = build_caps_line("TRIYAANS", word_cx, 108.0, 0.72, tracking=14.0)
    d_main_sh, _ = build_caps_line("TRIYAANS", word_cx + 2.0, 110.5, 0.72, tracking=14.0)
    # Subtitle scale bumped from 0.22 -> 0.26 so even A counter survives 32px lockup check!
    d_sub, w_sub = build_caps_line("SOUTH INDIAN", word_cx, 168.0, 0.26, tracking=30.0)

    rule_w = max(32.0, round((w_main - w_sub - 26.0) / 2.0, 1))
    x_l0 = round(word_cx - w_main / 2.0, 1)
    x_l1 = round(x_l0 + rule_w, 1)
    x_r1 = round(word_cx + w_main / 2.0, 1)
    x_r0 = round(x_r1 - rule_w, 1)
    rules = (
        f"M{x_l0:g} 166 H{x_l1:g} V170 H{x_l0:g} Z "
        f"M{x_r0:g} 166 H{x_r1:g} V170 H{x_r0:g} Z"
    )

    total_w = int(math.ceil(word_cx + w_main / 2.0 + 28.0))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {total_w} 256" width="{total_w}" height="256" role="img" aria-labelledby="title">
  <title id="title">{title}</title>
  <defs>{defs_inner}</defs>
  <g id="symbol" transform="translate({sym_x:g},{sym_y:g}) scale({sym_scale:g})">{sym_inner}</g>
  <g id="wordmark">
    <path fill="{word_sh_hex}" fill-rule="evenodd" d="{d_main_sh}"/>
    <path fill="{word_fg_hex}" fill-rule="evenodd" d="{d_main_fg}"/>
    <path fill="{accent_hex}" d="{rules}"/>
    <path fill="{sub_hex}" fill-rule="evenodd" d="{d_sub}"/>
  </g>
</svg>
"""


def write_all(tag_dir, suffix=""):
    os.makedirs(tag_dir, exist_ok=True)
    sym_a = build_concept_a_symbol()
    sym_b = build_concept_b_symbol()
    sym_c = build_concept_c_symbol()

    files = {
        "01-emerald-brass-uruli-symbol": sym_a,
        "01-emerald-brass-uruli-flat": build_concept_a_flat(),
        "01-emerald-brass-uruli-lockup": build_lockup(
            sym_a, "#0B3522", "#CFA23B", "#C88E24", "#5A3B08",
            "Triyaans — Emerald and Brass Uruli Medallion Lockup",
        ),
        "02-copper-espresso-davara-symbol": sym_b,
        "02-copper-espresso-davara-flat": build_concept_b_flat(),
        "02-copper-espresso-davara-lockup": build_lockup(
            sym_b, "#240D05", "#DF842C", "#C86A1E", "#6B2D0C",
            "Triyaans — Copper and Espresso Davara T Lockup",
        ),
        "03-terracotta-mandapa-crest-symbol": sym_c,
        "03-terracotta-mandapa-crest-flat": build_concept_c_flat(),
        "03-terracotta-mandapa-crest-lockup": build_lockup(
            sym_c, "#4A0D09", "#DF9D2E", "#C8831A", "#7A1F14",
            "Triyaans — Terracotta and Gold Mandapa Crest Lockup",
        ),
    }
    out_paths = []
    for stem, content in files.items():
        p = os.path.join(tag_dir, f"{stem}{suffix}.svg")
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(content)
        out_paths.append(p)
    return out_paths


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "final"
    if mode == "v1":
        paths = write_all(os.path.join(ROOT, "iterations"), suffix="-v1")
    elif mode == "v2":
        paths = write_all(os.path.join(ROOT, "iterations"), suffix="-v2")
    else:
        paths = write_all(os.path.join(ROOT, "concepts"), suffix="")
    print(f"wrote {len(paths)} SVGs for mode={mode}")
