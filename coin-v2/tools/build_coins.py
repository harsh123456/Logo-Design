#!/usr/bin/env python3
"""Build high-resolution, deeply sculpted iterations of 3d-04-brass-enamel-coin.

Produces 1024x1024 pure-vector SVG masters (zero <text>, zero <filter>, zero <image>)
with custom editorial wedge-serif typography, multi-tier machined coin bezels,
consistent 315-deg key-light bevel relief, faceted studs, and sculpted uruli/cloche/leaves.
"""
import html
import math
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ITER_DIR = os.path.join(ROOT, "iterations")
SHEET_DIR = os.path.join(ROOT, "sheets")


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
    sw = 1 if cw else 0
    xl, xr = round(cx - r, 2), round(cx + r, 2)
    cy = round(cy, 2)
    r = round(r, 2)
    return f"M{xl:g} {cy:g} A{r:g} {r:g} 0 1 {sw} {xr:g} {cy:g} A{r:g} {r:g} 0 1 {sw} {xl:g} {cy:g} Z"


def ring_path(cx, cy, r_out, r_in):
    return f"{circle_path(cx, cy, r_out, True)} {circle_path(cx, cy, r_in, False)}"


def faceted_diamond_stud(cx, cy, rx=19.0, ry=25.0):
    """4-facet concave pyramidal compass stud with crisp 315-deg lighting planes."""
    kx, ky = rx * 0.40, ry * 0.40
    full_pinch = (
        f"M{cx:.2f} {cy - ry:.2f} "
        f"Q{cx + kx * 0.42:.2f} {cy - ky * 0.42:.2f} {cx + rx:.2f} {cy:.2f} "
        f"Q{cx + kx * 0.42:.2f} {cy + ky * 0.42:.2f} {cx:.2f} {cy + ry:.2f} "
        f"Q{cx - kx * 0.42:.2f} {cy + ky * 0.42:.2f} {cx - rx:.2f} {cy:.2f} "
        f"Q{cx - kx * 0.42:.2f} {cy - ky * 0.42:.2f} {cx:.2f} {cy - ry:.2f} Z"
    )
    f_tl = f"M{cx:.2f} {cy:.2f} L{cx - rx:.2f} {cy:.2f} Q{cx - kx * 0.42:.2f} {cy - ky * 0.42:.2f} {cx:.2f} {cy - ry:.2f} Z"
    f_tr = f"M{cx:.2f} {cy:.2f} L{cx:.2f} {cy - ry:.2f} Q{cx + kx * 0.42:.2f} {cy - ky * 0.42:.2f} {cx + rx:.2f} {cy:.2f} Z"
    f_bl = f"M{cx:.2f} {cy:.2f} L{cx:.2f} {cy + ry:.2f} Q{cx - kx * 0.42:.2f} {cy + ky * 0.42:.2f} {cx - rx:.2f} {cy:.2f} Z"
    f_br = f"M{cx:.2f} {cy:.2f} L{cx + rx:.2f} {cy:.2f} Q{cx + kx * 0.42:.2f} {cy + ky * 0.42:.2f} {cx:.2f} {cy + ry:.2f} Z"
    return {"full": full_pinch, "tl": f_tl, "tr": f_tr, "bl": f_bl, "br": f_br}


def reeded_coin_edge(cx, cy, r_outer, tooth_depth=5.5, count=120):
    """Crisp scalloped coin-milled / reeded outer rim perimeter for sovereign medallion craft."""
    parts = []
    step = 360.0 / count
    for i in range(count):
        a1 = math.radians(i * step)
        am = math.radians((i + 0.5) * step)
        a2 = math.radians((i + 1) * step)
        p1 = (cx + r_outer * math.cos(a1), cy + r_outer * math.sin(a1))
        pm = (cx + (r_outer + tooth_depth) * math.cos(am), cy + (r_outer + tooth_depth) * math.sin(am))
        p2 = (cx + r_outer * math.cos(a2), cy + r_outer * math.sin(a2))
        if i == 0:
            parts.append(f"M{p1[0]:.2f} {p1[1]:.2f}")
        parts.append(f"Q{pm[0]:.2f} {pm[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}")
    parts.append("Z")
    return " ".join(parts)


# ==============================================================================
# BESPOKE EDITORIAL WEDGE-SERIF CAPITAL TYPOGRAPHY (0..100 cap height, x centered at 0)
# Refined Round 2: crisp serif spurs on C & S, seamless R leg junction, balanced U & kerns
# ==============================================================================
def _editorial_glyphs():
    sw = 16.5        # main vertical stem
    sr = 6.2         # crisp wedge-serif overhang

    # T (width 76)
    w_T = 76.0
    hw_T = w_T / 2
    g_T = [
        ("M", (-hw_T, 0)), ("L", (hw_T, 0)),
        ("L", (hw_T - 2.8, 19.5)), ("L", (hw_T - 8.5, 19.5)),
        ("C", (hw_T - 10.5, 13.5), (hw_T - 15.5, 12.0), (hw_T - 23.5, 12.0)),
        ("L", (sw / 2 + 4.5, 12.0)),
        ("C", (sw / 2 + 1.0, 16.5), (sw / 2, 21.5), (sw / 2, 27.5)),
        ("L", (sw / 2, 82.0)),
        ("C", (sw / 2, 91.0), (sw / 2 + 2.5, 95.5), (sw / 2 + sr + 2.0, 96.5)),
        ("L", (sw / 2 + sr + 2.0, 100.0)),
        ("L", (-sw / 2 - sr - 2.0, 100.0)),
        ("L", (-sw / 2 - sr - 2.0, 96.5)),
        ("C", (-sw / 2 - 2.5, 95.5), (-sw / 2, 91.0), (-sw / 2, 82.0)),
        ("L", (-sw / 2, 27.5)),
        ("C", (-sw / 2, 21.5), (-sw / 2 - 1.0, 16.5), (-sw / 2 - 4.5, 12.0)),
        ("L", (-hw_T + 23.5, 12.0)),
        ("C", (-hw_T + 15.5, 12.0), (-hw_T + 10.5, 13.5), (-hw_T + 8.5, 19.5)),
        ("L", (-hw_T + 2.8, 19.5)), ("Z",),
    ]

    # R (width 78) - smooth bowl-to-leg flow, zero inner step kink
    w_R = 78.0
    hw_R = w_R / 2
    lx = -hw_R + 5.0
    g_R = [
        ("M", (lx - sr, 0)), ("L", (4.0, 0)),
        ("C", (24.0, 0), (hw_R - 4.0, 10.0), (hw_R - 4.0, 26.5)),
        ("C", (hw_R - 4.0, 41.0), (24.5, 50.0), (10.5, 52.5)),
        ("L", (hw_R - 3.0, 88.5)),
        ("C", (hw_R - 1.0, 94.0), (hw_R + 1.5, 96.2), (hw_R + 5.0, 96.5)),
        ("L", (hw_R + 5.0, 100.0)),
        ("L", (19.0, 100.0)),
        ("L", (-3.0, 54.5)),
        ("L", (lx + sw, 54.5)),
        ("L", (lx + sw, 82.0)),
        ("C", (lx + sw, 91.0), (lx + sw + 2.0, 95.5), (lx + sw + sr, 96.5)),
        ("L", (lx + sw + sr, 100.0)),
        ("L", (lx - sr, 100.0)),
        ("L", (lx - sr, 96.5)),
        ("C", (lx - 2.0, 95.5), (lx, 91.0), (lx, 82.0)),
        ("L", (lx, 18.0)),
        ("C", (lx, 9.0), (lx - 2.0, 4.5), (lx - sr, 3.5)), ("Z",),
        ("M", (lx + sw, 11.5)), ("L", (lx + sw, 44.0)), ("L", (2.5, 44.0)),
        ("C", (14.5, 44.0), (hw_R - 21.0, 38.0), (hw_R - 21.0, 27.5)),
        ("C", (hw_R - 21.0, 17.5), (14.5, 11.5), (2.5, 11.5)), ("Z",),
    ]

    # I (width 36)
    w_I = 36.0
    g_I = [
        ("M", (-sw / 2 - sr - 1.0, 0)), ("L", (sw / 2 + sr + 1.0, 0)),
        ("L", (sw / 2 + sr + 1.0, 3.5)),
        ("C", (sw / 2 + 2.0, 4.5), (sw / 2, 9.0), (sw / 2, 18.0)),
        ("L", (sw / 2, 82.0)),
        ("C", (sw / 2, 91.0), (sw / 2 + 2.0, 95.5), (sw / 2 + sr + 1.0, 96.5)),
        ("L", (sw / 2 + sr + 1.0, 100.0)),
        ("L", (-sw / 2 - sr - 1.0, 100.0)),
        ("L", (-sw / 2 - sr - 1.0, 96.5)),
        ("C", (-sw / 2 - 2.0, 95.5), (-sw / 2, 91.0), (-sw / 2, 82.0)),
        ("L", (-sw / 2, 18.0)),
        ("C", (-sw / 2, 9.0), (-sw / 2 - 2.0, 4.5), (-sw / 2 - sr - 1.0, 3.5)), ("Z",),
    ]

    # Y (width 78)
    w_Y = 78.0
    hw_Y = w_Y / 2
    g_Y = [
        ("M", (-hw_Y - 2.0, 0)), ("L", (-hw_Y + 24.0, 0)),
        ("L", (-hw_Y + 24.0, 3.5)),
        ("C", (-hw_Y + 20.5, 4.5), (-hw_Y + 19.0, 7.5), (-hw_Y + 20.5, 11.5)),
        ("L", (1.5, 48.0)),
        ("L", (hw_Y - 19.0, 11.5)),
        ("C", (hw_Y - 17.5, 7.5), (hw_Y - 19.0, 4.5), (hw_Y - 22.0, 3.5)),
        ("L", (hw_Y - 22.0, 0)), ("L", (hw_Y + 2.0, 0)),
        ("L", (hw_Y + 2.0, 3.5)),
        ("C", (hw_Y - 2.5, 4.5), (hw_Y - 5.5, 7.5), (hw_Y - 8.0, 12.5)),
        ("L", (sw / 2, 54.0)),
        ("L", (sw / 2, 82.0)),
        ("C", (sw / 2, 91.0), (sw / 2 + 2.0, 95.5), (sw / 2 + sr + 1.5, 96.5)),
        ("L", (sw / 2 + sr + 1.5, 100.0)),
        ("L", (-sw / 2 - sr - 1.5, 100.0)),
        ("L", (-sw / 2 - sr - 1.5, 96.5)),
        ("C", (-sw / 2 - 2.0, 95.5), (-sw / 2, 91.0), (-sw / 2, 82.0)),
        ("L", (-sw / 2, 54.0)),
        ("L", (-hw_Y + 6.5, 12.5)),
        ("C", (-hw_Y + 4.0, 7.5), (-hw_Y + 1.5, 4.5), (-hw_Y - 2.0, 3.5)), ("Z",),
    ]

    # A (width 84)
    w_A = 84.0
    hw_A = w_A / 2
    g_A = [
        ("M", (-8.0, -1.5)), ("L", (8.5, -1.5)),
        ("L", (hw_A - 4.0, 86.0)),
        ("C", (hw_A - 2.0, 93.0), (hw_A + 0.5, 95.5), (hw_A + 4.0, 96.5)),
        ("L", (hw_A + 4.0, 100.0)),
        ("L", (14.5, 100.0)),
        ("L", (14.5, 96.5)),
        ("C", (18.5, 95.5), (20.5, 93.0), (19.0, 86.0)),
        ("L", (14.8, 74.0)),
        ("L", (-15.5, 74.0)),
        ("L", (-19.5, 86.0)),
        ("C", (-21.0, 93.0), (-19.0, 95.5), (-15.0, 96.5)),
        ("L", (-15.0, 100.0)),
        ("L", (-hw_A - 4.0, 100.0)),
        ("L", (-hw_A - 4.0, 96.5)),
        ("C", (-hw_A - 0.5, 95.5), (-hw_A + 2.0, 93.0), (-hw_A + 4.5, 86.0)), ("Z",),
        ("M", (-0.8, 21.0)), ("L", (-12.0, 62.5)), ("L", (11.2, 62.5)), ("Z",),
    ]

    # N (width 80)
    w_N = 80.0
    hw_N = w_N / 2
    nx_l, nx_r = -hw_N + 5.5, hw_N - 5.5
    g_N = [
        ("M", (nx_l - sr, 0)), ("L", (nx_l + 15.5, 0)),
        ("L", (nx_r - 13.5, 67.5)),
        ("L", (nx_r - 13.5, 16.0)),
        ("C", (nx_r - 13.5, 8.0), (nx_r - 15.5, 4.5), (nx_r - 19.5, 3.5)),
        ("L", (nx_r - 19.5, 0)), ("L", (nx_r + sr, 0)), ("L", (nx_r + sr, 3.5)),
        ("C", (nx_r + 1.5, 4.5), (nx_r, 8.0), (nx_r, 16.0)),
        ("L", (nx_r, 101.5)), ("L", (nx_r - 12.5, 101.5)),
        ("L", (nx_l + 13.5, 29.5)),
        ("L", (nx_l + 13.5, 84.0)),
        ("C", (nx_l + 13.5, 92.0), (nx_l + 15.5, 95.5), (nx_l + 19.5, 96.5)),
        ("L", (nx_l + 19.5, 100.0)), ("L", (nx_l - sr, 100.0)), ("L", (nx_l - sr, 96.5)),
        ("C", (nx_l - 1.5, 95.5), (nx_l, 92.0), (nx_l, 84.0)),
        ("L", (nx_l, 16.0)),
        ("C", (nx_l, 8.0), (nx_l - 1.5, 4.5), (nx_l - sr, 3.5)), ("Z",),
    ]

    # Apostrophe ' (width 32)
    w_AP = 32.0
    g_AP = [
        ("M", (-1.0, -2.0)),
        ("C", (8.0, -2.0), (13.5, 4.5), (13.5, 15.0)),
        ("C", (13.5, 29.5), (3.0, 41.0), (-10.0, 45.5)),
        ("L", (-13.0, 39.0)),
        ("C", (-3.5, 34.5), (1.0, 28.0), (1.0, 22.0)),
        ("C", (-6.2, 21.5), (-11.5, 16.0), (-11.5, 9.2)),
        ("C", (-11.5, 2.5), (-6.8, -2.0), (-1.0, -2.0)), ("Z",),
    ]

    # S (width 70) - sculpted editorial S with smooth tapered wedge-serif terminals
    w_S = 70.0
    hw_S = w_S / 2
    g_S = [
        ("M", (-hw_S + 2.5, 70.0)),
        ("L", (-hw_S + 8.0, 69.5)),
        ("C", (-hw_S + 14.0, 82.0), (-6.5, 89.5), (3.0, 89.5)),
        ("C", (14.5, 89.5), (21.0, 83.5), (21.0, 74.5)),
        ("C", (21.0, 64.5), (13.5, 59.5), (-4.0, 54.0)),
        ("C", (-23.0, 48.0), (-hw_S + 4.5, 38.5), (-hw_S + 4.5, 24.0)),
        ("C", (-hw_S + 4.5, 7.5), (-14.5, -2.5), (2.5, -2.5)),
        ("C", (12.5, -2.5), (19.5, 0.0), (24.5, 3.0)),
        ("C", (26.5, 4.0), (28.0, 2.0), (29.0, -0.5)),
        ("L", (32.0, -0.5)), ("L", (32.5, 24.5)), ("L", (27.0, 25.0)),
        ("C", (22.5, 14.5), (13.0, 10.0), (2.5, 10.0)),
        ("C", (-8.5, 10.0), (-14.5, 15.0), (-14.5, 22.8)),
        ("C", (-14.5, 31.2), (-7.5, 35.8), (9.5, 41.2)),
        ("C", (28.5, 47.2), (hw_S - 1.5, 56.5), (hw_S - 1.5, 72.5)),
        ("C", (hw_S - 1.5, 91.5), (21.5, 102.5), (1.5, 102.5)),
        ("C", (-10.0, 102.5), (-18.5, 99.5), (-24.5, 95.5)),
        ("C", (-27.0, 94.0), (-28.5, 96.5), (-29.5, 100.0)),
        ("L", (-33.0, 100.0)), ("Z",),
    ]

    # F (width 68)
    w_F = 68.0
    hw_F = w_F / 2
    fx = -hw_F + 7.0
    g_F = [
        ("M", (fx - sr, 0)), ("L", (hw_F - 2.0, 0)),
        ("L", (hw_F - 3.5, 19.0)), ("L", (hw_F - 9.0, 19.0)),
        ("C", (hw_F - 11.0, 13.5), (hw_F - 16.0, 11.8), (hw_F - 23.5, 11.8)),
        ("L", (fx + sw, 11.8)), ("L", (fx + sw, 43.5)),
        ("L", (hw_F - 18.0, 43.5)),
        ("C", (hw_F - 13.5, 43.5), (hw_F - 11.0, 41.5), (hw_F - 10.0, 38.0)),
        ("L", (hw_F - 6.5, 38.0)), ("L", (hw_F - 6.5, 60.5)), ("L", (hw_F - 10.0, 60.5)),
        ("C", (hw_F - 11.0, 57.0), (hw_F - 13.5, 55.0), (hw_F - 18.0, 55.0)),
        ("L", (fx + sw, 55.0)), ("L", (fx + sw, 82.0)),
        ("C", (fx + sw, 91.0), (fx + sw + 2.0, 95.5), (fx + sw + sr + 1.0, 96.5)),
        ("L", (fx + sw + sr + 1.0, 100.0)),
        ("L", (fx - sr, 100.0)), ("L", (fx - sr, 96.5)),
        ("C", (fx - 2.0, 95.5), (fx, 91.0), (fx, 82.0)),
        ("L", (fx, 18.0)),
        ("C", (fx, 9.0), (fx - 2.0, 4.5), (fx - sr, 3.5)), ("Z",),
    ]

    # O (width 86)
    w_O = 86.0
    hw_O = w_O / 2
    g_O = [
        ("M", (0, -2.5)), ("C", (26.5, -2.5), (hw_O, 18.5), (hw_O, 50.0)),
        ("C", (hw_O, 81.5), (26.5, 102.5), (0, 102.5)),
        ("C", (-26.5, 102.5), (-hw_O, 81.5), (-hw_O, 50.0)),
        ("C", (-hw_O, 18.5), (-26.5, -2.5), (0, -2.5)), ("Z",),
        ("M", (0, 10.0)), ("C", (-16.0, 10.0), (-hw_O + 18.5, 25.5), (-hw_O + 18.5, 50.0)),
        ("C", (-hw_O + 18.5, 74.5), (-16.0, 90.0), (0, 90.0)),
        ("C", (16.0, 90.0), (hw_O - 18.5, 74.5), (hw_O - 18.5, 50.0)),
        ("C", (hw_O - 18.5, 25.5), (16.0, 10.0), (0, 10.0)), ("Z",),
    ]

    # D (width 78)
    w_D = 78.0
    hw_D = w_D / 2
    dx_l = -hw_D + 5.5
    g_D = [
        ("M", (dx_l - sr, 0)), ("L", (-3.0, 0)),
        ("C", (25.0, 0), (hw_D, 18.5), (hw_D, 50.0)),
        ("C", (hw_D, 81.5), (25.0, 100.0), (-3.0, 100.0)),
        ("L", (dx_l - sr, 100.0)), ("L", (dx_l - sr, 96.5)),
        ("C", (dx_l - 2.0, 95.5), (dx_l, 91.0), (dx_l, 82.0)),
        ("L", (dx_l, 18.0)),
        ("C", (dx_l, 9.0), (dx_l - 2.0, 4.5), (dx_l - sr, 3.5)), ("Z",),
        ("M", (dx_l + sw, 12.0)), ("L", (dx_l + sw, 88.0)), ("L", (-4.0, 88.0)),
        ("C", (15.5, 88.0), (hw_D - 18.0, 73.5), (hw_D - 18.0, 50.0)),
        ("C", (hw_D - 18.0, 26.5), (15.5, 12.0), (-4.0, 12.0)), ("Z",),
    ]

    # C (width 78) - with authentic chiseled editorial serif spurs
    w_C = 78.0
    hw_C = w_C / 2
    g_C = [
        ("M", (hw_C - 3.5, 23.0)),
        ("L", (hw_C - 5.0, -1.0)), ("L", (hw_C - 8.5, -1.0)), ("L", (hw_C - 11.0, 3.0)),
        ("C", (22.0, -1.5), (13.0, -2.5), (4.0, -2.5)),
        ("C", (-23.0, -2.5), (-hw_C, 18.5), (-hw_C, 50.0)),
        ("C", (-hw_C, 81.5), (-23.0, 102.5), (4.0, 102.5)),
        ("C", (15.5, 102.5), (25.5, 99.5), (hw_C - 4.0, 93.0)),
        ("L", (hw_C - 1.5, 74.0)), ("L", (hw_C - 10.5, 72.5)),
        ("C", (hw_C - 13.5, 83.5), (17.5, 89.5), (5.0, 89.5)),
        ("C", (-11.5, 89.5), (-hw_C + 18.5, 74.0), (-hw_C + 18.5, 50.0)),
        ("C", (-hw_C + 18.5, 26.0), (-11.5, 10.5), (5.0, 10.5)),
        ("C", (18.5, 10.5), (hw_C - 13.0, 16.0), (hw_C - 9.5, 24.5)), ("Z",),
    ]

    # U (width 78) - balanced classic editorial U
    w_U = 78.0
    hw_U = w_U / 2
    ux_l, ux_r = -hw_U + 6.0, hw_U - 6.0
    g_U = [
        ("M", (ux_l - sr, 0)), ("L", (ux_l + sw + sr, 0)), ("L", (ux_l + sw + sr, 3.5)),
        ("C", (ux_l + sw + 2.0, 4.5), (ux_l + sw, 9.0), (ux_l + sw, 18.0)),
        ("L", (ux_l + sw, 60.0)),
        ("C", (ux_l + sw, 79.0), (-14.5, 89.5), (0.5, 89.5)),
        ("C", (15.5, 89.5), (ux_r - 14.5, 79.0), (ux_r - 14.5, 60.0)),
        ("L", (ux_r - 14.5, 18.0)),
        ("C", (ux_r - 14.5, 9.0), (ux_r - 16.5, 4.5), (ux_r - 14.5 - sr, 3.5)),
        ("L", (ux_r - 14.5 - sr, 0)), ("L", (ux_r + sr, 0)), ("L", (ux_r + sr, 3.5)),
        ("C", (ux_r + 1.5, 4.5), (ux_r, 9.0), (ux_r, 18.0)),
        ("L", (ux_r, 60.0)),
        ("C", (ux_r, 87.5), (24.0, 102.5), (0.0, 102.5)),
        ("C", (-24.5, 102.5), (ux_l, 87.5), (ux_l, 60.0)),
        ("L", (ux_l, 18.0)),
        ("C", (ux_l, 9.0), (ux_l - 2.0, 4.5), (ux_l - sr, 3.5)), ("Z",),
    ]

    return {
        "T": (w_T, g_T), "R": (w_R, g_R), "I": (w_I, g_I), "Y": (w_Y, g_Y),
        "A": (w_A, g_A), "N": (w_N, g_N), "’": (w_AP, g_AP), "S": (w_S, g_S),
        "F": (w_F, g_F), "O": (w_O, g_O), "D": (w_D, g_D), "C": (w_C, g_C),
        "U": (w_U, g_U),
    }


GLYPHS = _editorial_glyphs()
KERNS = {
    ("T", "R"): -1.5, ("R", "I"): 2.0, ("I", "Y"): -2.0, ("Y", "A"): -13.0,
    ("A", "A"): 3.0, ("A", "N"): 0.5, ("N", "’"): -4.5, ("’", "S"): -3.5,
    ("F", "O"): -4.5, ("O", "O"): 2.5, ("O", "D"): 2.0,
    ("C", "O"): 2.0, ("O", "U"): 2.5, ("U", "R"): 2.0, ("R", "T"): -5.0,
}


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


def build_caps_arc(text, cx, cy, r_mid, scale, tracking=20.0, top=True):
    space_w = max(58.0, 44.0 + tracking * 1.1)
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
# SCULPTED CENTRAL EMBLEM (Round 2: seamless bowl-to-foot shadow, architectural
# cloche dome narrower than uruli mouth -> zero burger silhouette, fuller spice-leaves)
# ==============================================================================
def _sculpted_leaf(cx, cy, length, hw, ang_deg=0.0, piv=(512.0, 424.0), dx=0.0, dy=0.0):
    tip = (cx, cy - length)
    base = (cx, cy)
    l1 = (cx - hw * 1.06, cy - length * 0.28)
    l2 = (cx - hw * 0.88, cy - length * 0.66)
    r1 = (cx + hw * 1.06, cy - length * 0.28)
    r2 = (cx + hw * 0.88, cy - length * 0.66)
    mid_top = (cx, cy - length * 0.93)
    mid_bot = (cx, cy - length * 0.05)

    a = math.radians(ang_deg)
    ca, sa = math.cos(a), math.sin(a)

    def xf(pt):
        px, py = pt[0] - piv[0], pt[1] - piv[1]
        return round(piv[0] + px * ca - py * sa + dx, 2), round(piv[1] + px * sa + py * ca + dy, 2)

    T = xf(tip)
    B = xf(base)
    L1, L2 = xf(l1), xf(l2)
    R1, R2 = xf(r1), xf(r2)
    MT, MB = xf(mid_top), xf(mid_bot)

    full = (
        f"M{T[0]:g} {T[1]:g} "
        f"C{R2[0]:g} {R2[1]:g} {R1[0]:g} {R1[1]:g} {B[0]:g} {B[1]:g} "
        f"C{L1[0]:g} {L1[1]:g} {L2[0]:g} {L2[1]:g} {T[0]:g} {T[1]:g} Z"
    )
    left_facet = (
        f"M{T[0]:g} {T[1]:g} L{B[0]:g} {B[1]:g} "
        f"C{L1[0]:g} {L1[1]:g} {L2[0]:g} {L2[1]:g} {T[0]:g} {T[1]:g} Z"
    )
    right_facet = (
        f"M{T[0]:g} {T[1]:g} "
        f"C{R2[0]:g} {R2[1]:g} {R1[0]:g} {R1[1]:g} {B[0]:g} {B[1]:g} Z"
    )
    dx_n = -math.cos(a) * 1.6
    dy_n = -math.sin(a) * 1.6
    ridge = (
        f"M{MT[0]:g} {MT[1]:g} L{MB[0]:g} {MB[1]:g} "
        f"L{round(MB[0] + dx_n, 2):g} {round(MB[1] + dy_n, 2):g} "
        f"L{round(MT[0] + dx_n, 2):g} {round(MT[1] + dy_n, 2):g} Z"
    )
    return full, left_facet, right_facet, ridge


def build_central_emblem(cx=512.0, cy=512.0, s=1.0, dx=0.0, dy=0.0):
    def P():
        return PathBuilder(cx - 512.0 * s + dx, cy - 512.0 * s + dy, s)

    # --- 1. URULI VESSEL (y = 516 .. 668) ---
    # Turned flanged rolled rim with ear shoulders (x = 368 .. 656, y = 516 .. 546)
    rim_body = (
        P().M(384, 516).H(640)
        .C(649, 516, 656, 522, 656, 531)
        .C(656, 540, 649, 546, 640, 546)
        .C(631, 546, 625, 542.5, 621, 541)
        .H(403)
        .C(399, 542.5, 393, 546, 384, 546)
        .C(375, 546, 368, 540, 368, 531)
        .C(368, 522, 375, 516, 384, 516).Z().d()
    )
    # Smooth curved upper highlight along rolled rim (no flat straight cut!)
    rim_hi = (
        P().M(385, 518.5).H(639)
        .C(644.5, 518.5, 649, 521, 650.5, 524.5)
        .C(643, 522.5, 636, 522, 628, 522)
        .H(396)
        .C(388, 522, 381, 522.5, 373.5, 524.5)
        .C(375, 521, 379.5, 518.5, 385, 518.5).Z().d()
    )
    # Curved lower-bevel shadow under rolled rim (tapers cleanly around ear curves)
    rim_under = (
        P().M(374, 537)
        .C(380, 540, 390, 541, 403, 541)
        .H(621)
        .C(634, 541, 644, 540, 650, 537)
        .C(647, 543, 642, 546, 637, 546)
        .C(629, 546, 624, 542.5, 621, 541)
        .H(403)
        .C(400, 542.5, 395, 546, 387, 546)
        .C(382, 546, 377, 543, 374, 537).Z().d()
    )
    # Recessed neck shadow groove between rim and bowl belly
    neck_groove = (
        P().M(401, 544).H(623).V(553).H(401).Z().d()
    )

    # Turned bowl belly + pedestal foot (x = 400 .. 624, y = 548 .. 666)
    bowl_body = (
        P().M(400, 548).H(624)
        .C(624, 595, 594, 628, 558, 642)
        .L(566, 657)
        .C(568, 661, 565, 666, 559, 666)
        .H(465)
        .C(459, 666, 456, 661, 458, 657)
        .L(466, 642)
        .C(430, 628, 400, 595, 400, 548).Z().d()
    )
    # Main left specular curved reflection on spun brass belly
    bowl_hi_main = (
        P().M(414, 553).H(444)
        .C(445, 592, 456, 621, 476, 637)
        .C(445, 622, 417, 592, 414, 553).Z().d()
    )
    # Secondary grazing highlight sliver on far-left outer curve
    bowl_hi_edge = (
        P().M(403, 552).H(409)
        .C(410, 588, 431, 619, 460, 635)
        .C(427, 619, 405, 590, 403, 552).Z().d()
    )
    # Seamless burnished core shadow flowing smoothly from bowl right side down into foot!
    bowl_core_sh = (
        P().M(548, 548).H(617)
        .C(616, 592, 588, 625, 552, 640)
        .L(561, 657)
        .C(562.5, 661, 561, 666, 556, 666)
        .H(524)
        .L(531, 642)
        .C(550, 618, 562, 586, 548, 548).Z().d()
    )
    # Warm reflected bounce-light sliver along far-right edge
    bowl_bounce = (
        P().M(616, 553).H(622)
        .C(621, 593, 593, 625, 560, 639)
        .C(591, 623, 615, 591, 616, 553).Z().d()
    )
    # Pedestal foot collar catch-light (stops cleanly before core shadow)
    foot_hi = (
        P().M(466, 643).H(531).L(529, 648).H(464).Z().d()
    )
    foot_sh = (
        P().M(459, 659).H(565)
        .C(565, 663, 563, 666, 559, 666)
        .H(465)
        .C(461, 666, 459, 663, 459, 659).Z().d()
    )

    # --- 2. ARCHITECTURAL CLOCHE / HEARTH DOME (narrower than bowl mouth: x = 420 .. 604) ---
    # Smooth vaulted brass lid with rounded finial knop bead & stepped base plinth
    dome_full = (
        P().M(430, 481)
        .C(437, 444, 469, 428, 498, 427)
        .C(499, 419, 505, 415, 512, 415)
        .C(519, 415, 525, 419, 526, 427)
        .C(555, 428, 587, 444, 594, 481)
        .L(602, 484).L(604, 493).H(420).L(422, 484).Z().d()
    )
    # Lit dome curved highlight (top-left parabolic reflection + finial catch-light)
    dome_hi = (
        P().M(436, 479)
        .C(443, 449, 471, 434, 502, 431)
        .C(484, 441, 469, 458, 463, 479).Z().d()
        + " " +
        P().M(502, 424).C(502, 419, 506, 416.5, 511, 416.5).C(508, 419, 506, 422, 506, 425).Z().d()
    )
    # Base plinth bevel highlight
    dome_lip_hi = (
        P().M(422, 483.5).H(602).L(602.5, 486.5).H(421.5).Z().d()
    )
    # Shaded right slope of dome
    dome_sh = (
        P().M(524, 427)
        .C(556, 430, 586, 447, 593, 481)
        .L(602, 484).L(604, 493).H(538)
        .C(554, 471, 548, 446, 524, 427).Z().d()
    )
    # Warm right bounce on dome
    dome_bounce = (
        P().M(577, 450)
        .C(587, 460, 591, 471, 592, 480)
        .H(586)
        .C(584, 471, 581, 460, 577, 450).Z().d()
    )

    # --- 3. THREE FACETED SPICE-LEAVES / FLAME PETALS (y = 324 .. 400, crisp 15u gap above finial) ---
    lc = _sculpted_leaf(512.0, 398.0, 74.0, 18.5, 0.0, (512.0, 398.0), dx=dx, dy=dy)
    ll = _sculpted_leaf(512.0, 401.0, 62.0, 15.5, -34.0, (512.0, 401.0), dx=-29.0 + dx, dy=4.5 + dy)
    lr = _sculpted_leaf(512.0, 401.0, 62.0, 15.5, 34.0, (512.0, 401.0), dx=29.0 + dx, dy=4.5 + dy)

    full_solid = f"{rim_body} {bowl_body} {dome_full} {lc[0]} {ll[0]} {lr[0]}"
    lit_planes = f"{rim_hi} {bowl_hi_main} {bowl_hi_edge} {foot_hi} {dome_hi} {dome_lip_hi}"
    shade_planes = f"{rim_under} {neck_groove} {bowl_core_sh} {foot_sh} {dome_sh}"
    bounce_planes = f"{bowl_bounce} {dome_bounce}"

    return {
        "full": full_solid,
        "lit": lit_planes,
        "shade": shade_planes,
        "bounce": bounce_planes,
        "leaf_c": lc,
        "leaf_l": ll,
        "leaf_r": lr,
    }


def _render_coin_svg(
    title,
    palette,
    has_terracotta_inlay=False,
    has_sovereign_milled=False,
):
    cx, cy = 512.0, 512.0
    r_coin = 456.0 if has_sovereign_milled else 460.0

    # Single smooth extruded brass coin edge wall (milled along perimeter when sovereign_milled!)
    coin_wall = (
        reeded_coin_edge(cx + 4.5, cy + 6.8, r_coin, tooth_depth=5.2, count=128)
        if has_sovereign_milled
        else circle_path(cx + 5.0, cy + 7.5, r_coin)
    )
    outer_edge_catch = (
        reeded_coin_edge(cx, cy, r_coin, tooth_depth=5.2, count=128)
        if has_sovereign_milled
        else circle_path(cx, cy, r_coin)
    )
    outer_crown = circle_path(cx, cy, 454.5)
    groove_ring = circle_path(cx, cy, 417.0)
    groove_floor = circle_path(cx, cy, 413.5)
    inner_bevel = circle_path(cx, cy, 409.5)

    # Enamel basin & cast shadow wall from raised inner rim
    r_enamel = 382.0
    enamel_shadow_wall = circle_path(cx, cy, r_enamel)
    enamel_pool = circle_path(cx + 4.5, cy + 6.5, 373.5)

    inlay_paths = ""
    if has_terracotta_inlay:
        # Tucked neatly at r = 228..244 with twin brass wire fillets -> wide 23u margin to typography!
        outer_collar_sh = ring_path(cx + 2.2, cy + 3.2, 249.5, 243.5)
        outer_collar_hi = ring_path(cx - 0.6, cy - 0.8, 249.5, 243.5)
        outer_collar = ring_path(cx, cy, 249.5, 243.5)
        terracotta_band = ring_path(cx, cy, 243.5, 227.5)
        terracotta_lit = ring_path(cx + 1.5, cy + 2.2, 243.5, 229.0)
        inlay_paths = f"""
    <path fill="{palette['enamel_shadow']}" fill-rule="evenodd" d="{outer_collar_sh}"/>
    <path fill="{palette['brass_spec']}" fill-rule="evenodd" d="{outer_collar_hi}"/>
    <path fill="url(#g_emboss)" fill-rule="evenodd" d="{outer_collar}"/>
    <path fill="{palette['terracotta_dark']}" fill-rule="evenodd" d="{terracotta_band}"/>
    <path fill="url(#g_terracotta)" fill-rule="evenodd" d="{terracotta_lit}"/>"""
    else:
        chapter_track = ring_path(cx, cy, 249.0, 246.0)
        inlay_paths = f"""
    <path fill="{palette['enamel_track']}" fill-rule="evenodd" d="{chapter_track}"/>"""

    # Inner medallion ring (sculpted half-round / twin-stepped chamfered collar)
    r_ring_out, r_ring_in = 230.0, 212.0
    inner_ring_cast_sh = ring_path(cx + 3.5, cy + 5.0, r_ring_out, r_ring_in)
    inner_ring_bevel_bot = ring_path(cx + 1.0, cy + 1.6, r_ring_out, r_ring_in)
    inner_ring_bevel_top = ring_path(cx - 0.8, cy - 1.0, r_ring_out, r_ring_in)
    inner_ring_face = ring_path(cx, cy, r_ring_out, r_ring_in)
    inner_ring_ridge = ring_path(cx, cy, r_ring_out - 4.0, r_ring_out - 7.5)

    sovereign_step_xml = ""
    if has_sovereign_milled:
        # Clean twin-stepped watch-bezel fillet + 4 subtle cardinal brass micro-studs (N/S/E/W)!
        outer_step_sh = ring_path(cx + 2.2, cy + 3.2, 245.5, 239.5)
        outer_step = ring_path(cx, cy, 245.5, 239.5)
        # 4 tiny cardinal faceted diamond pips at 12, 3, 6, 9 on the inner bezel track (r=221)
        pips = [
            faceted_diamond_stud(cx, cy - 221.0, 7.0, 7.0),
            faceted_diamond_stud(cx, cy + 221.0, 7.0, 7.0),
            faceted_diamond_stud(cx - 221.0, cy, 7.0, 7.0),
            faceted_diamond_stud(cx + 221.0, cy, 7.0, 7.0),
        ]
        p_sh = " ".join(
            faceted_diamond_stud(px + 1.2, py + 1.8, 7.0, 7.0)["full"]
            for px, py in [(cx, cy - 221.0), (cx, cy + 221.0), (cx - 221.0, cy), (cx + 221.0, cy)]
        )
        p_tl = " ".join(p["tl"] for p in pips)
        p_br = " ".join(p["br"] for p in pips)
        p_mid = " ".join(f"{p['tr']} {p['bl']}" for p in pips)
        sovereign_step_xml = f"""
    <path fill="{palette['enamel_shadow']}" fill-rule="evenodd" d="{outer_step_sh}"/>
    <path fill="url(#g_ring_face)" fill-rule="evenodd" d="{outer_step}"/>
    <path fill="{palette['brass_deep']}" d="{p_sh}"/>
    <path fill="{palette['brass_spec']}" d="{p_tl}"/>
    <path fill="{palette['brass_warm']}" d="{p_mid}"/>
    <path fill="{palette['brass_dark']}" d="{p_br}"/>"""

    basin_shadow = circle_path(cx, cy, r_ring_in)
    basin_pool = circle_path(cx + 3.5, cy + 5.0, r_ring_in - 6.5)

    # Typography arcs: TRIYAAN'S (top) & FOOD COURT (bottom)
    r_text = 310.0
    top_cast, _ = build_caps_arc("TRIYAAN’S", cx + 3.0, cy + 4.4, r_text, 0.72, tracking=20.0, top=True)
    top_extrude, _ = build_caps_arc("TRIYAAN’S", cx + 1.2, cy + 1.8, r_text, 0.72, tracking=20.0, top=True)
    top_hi, _ = build_caps_arc("TRIYAAN’S", cx - 0.7, cy - 0.9, r_text, 0.72, tracking=20.0, top=True)
    top_face, _ = build_caps_arc("TRIYAAN’S", cx, cy, r_text, 0.72, tracking=20.0, top=True)

    bot_cast, _ = build_caps_arc("FOOD COURT", cx + 3.0, cy + 4.4, r_text, 0.61, tracking=24.0, top=False)
    bot_extrude, _ = build_caps_arc("FOOD COURT", cx + 1.2, cy + 1.8, r_text, 0.61, tracking=24.0, top=False)
    bot_hi, _ = build_caps_arc("FOOD COURT", cx - 0.7, cy - 0.9, r_text, 0.61, tracking=24.0, top=False)
    bot_face, _ = build_caps_arc("FOOD COURT", cx, cy, r_text, 0.61, tracking=24.0, top=False)

    # Faceted 4-point compass rosette studs on exact r_text axis (9 o'clock & 3 o'clock)
    st_l_sh = faceted_diamond_stud(cx - r_text + 3.0, cy + 4.4, 19.0, 25.0)
    st_r_sh = faceted_diamond_stud(cx + r_text + 3.0, cy + 4.4, 19.0, 25.0)
    st_l_ex = faceted_diamond_stud(cx - r_text + 1.0, cy + 1.6, 19.0, 25.0)
    st_r_ex = faceted_diamond_stud(cx + r_text + 1.0, cy + 1.6, 19.0, 25.0)
    st_l = faceted_diamond_stud(cx - r_text, cy, 19.0, 25.0)
    st_r = faceted_diamond_stud(cx + r_text, cy, 19.0, 25.0)

    # Central sculpted emblem
    em_sh = build_central_emblem(cx + 4.0, cy + 6.0, s=1.0)
    em_ex = build_central_emblem(cx + 1.4, cy + 2.0, s=1.0)
    em_rim_hi = build_central_emblem(cx - 0.8, cy - 1.0, s=1.0)
    em = build_central_emblem(cx, cy, s=1.0)
    leaf_c, leaf_l, leaf_r = em["leaf_c"], em["leaf_l"], em["leaf_r"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024" role="img" aria-labelledby="title">
  <title id="title">{html.escape(title)}</title>
  <defs>
    <linearGradient id="g_coin_wall" gradientUnits="userSpaceOnUse" x1="140" y1="140" x2="884" y2="884">
      <stop offset="0%" stop-color="{palette['wall_top']}"/>
      <stop offset="55%" stop-color="{palette['wall_mid']}"/>
      <stop offset="85%" stop-color="{palette['wall_bounce']}"/>
      <stop offset="100%" stop-color="{palette['wall_deep']}"/>
    </linearGradient>
    <linearGradient id="g_edge_catch" gradientUnits="userSpaceOnUse" x1="120" y1="120" x2="904" y2="904">
      <stop offset="0%" stop-color="{palette['brass_spec']}"/>
      <stop offset="35%" stop-color="{palette['brass_hi']}"/>
      <stop offset="70%" stop-color="{palette['brass_dark']}"/>
      <stop offset="100%" stop-color="{palette['brass_deep']}"/>
    </linearGradient>
    <linearGradient id="g_crown_out" gradientUnits="userSpaceOnUse" x1="150" y1="150" x2="874" y2="874">
      <stop offset="0%" stop-color="{palette['brass_spec']}"/>
      <stop offset="18%" stop-color="{palette['brass_hi']}"/>
      <stop offset="44%" stop-color="{palette['brass_mid']}"/>
      <stop offset="62%" stop-color="{palette['brass_dark']}"/>
      <stop offset="84%" stop-color="{palette['brass_warm']}"/>
      <stop offset="100%" stop-color="{palette['brass_deep']}"/>
    </linearGradient>
    <linearGradient id="g_groove" gradientUnits="userSpaceOnUse" x1="160" y1="160" x2="864" y2="864">
      <stop offset="0%" stop-color="{palette['brass_deep']}"/>
      <stop offset="50%" stop-color="{palette['brass_dark']}"/>
      <stop offset="100%" stop-color="{palette['brass_mid']}"/>
    </linearGradient>
    <linearGradient id="g_inner_bevel" gradientUnits="userSpaceOnUse" x1="170" y1="170" x2="854" y2="854">
      <stop offset="0%" stop-color="{palette['brass_deep']}"/>
      <stop offset="35%" stop-color="{palette['brass_dark']}"/>
      <stop offset="72%" stop-color="{palette['brass_warm']}"/>
      <stop offset="100%" stop-color="{palette['brass_spec']}"/>
    </linearGradient>
    <radialGradient id="g_enamel_outer" gradientUnits="userSpaceOnUse" cx="430" cy="410" r="460">
      <stop offset="0%" stop-color="{palette['enamel_hi']}"/>
      <stop offset="58%" stop-color="{palette['enamel_mid']}"/>
      <stop offset="100%" stop-color="{palette['enamel_deep']}"/>
    </radialGradient>
    <radialGradient id="g_enamel_basin" gradientUnits="userSpaceOnUse" cx="465" cy="448" r="280">
      <stop offset="0%" stop-color="{palette['basin_hi']}"/>
      <stop offset="62%" stop-color="{palette['basin_mid']}"/>
      <stop offset="100%" stop-color="{palette['basin_deep']}"/>
    </radialGradient>
    <linearGradient id="g_emboss" gradientUnits="userSpaceOnUse" x1="250" y1="190" x2="770" y2="830">
      <stop offset="0%" stop-color="{palette['brass_spec']}"/>
      <stop offset="28%" stop-color="{palette['brass_hi']}"/>
      <stop offset="64%" stop-color="{palette['brass_warm']}"/>
      <stop offset="100%" stop-color="{palette['brass_mid']}"/>
    </linearGradient>
    <linearGradient id="g_ring_face" gradientUnits="userSpaceOnUse" x1="300" y1="290" x2="720" y2="730">
      <stop offset="0%" stop-color="{palette['brass_spec']}"/>
      <stop offset="30%" stop-color="{palette['brass_hi']}"/>
      <stop offset="62%" stop-color="{palette['brass_mid']}"/>
      <stop offset="86%" stop-color="{palette['brass_warm']}"/>
      <stop offset="100%" stop-color="{palette['brass_dark']}"/>
    </linearGradient>
    <linearGradient id="g_uruli_lathe" gradientUnits="userSpaceOnUse" x1="372" y1="530" x2="652" y2="620">
      <stop offset="0%" stop-color="{palette['brass_hi']}"/>
      <stop offset="22%" stop-color="{palette['brass_spec']}"/>
      <stop offset="50%" stop-color="{palette['brass_warm']}"/>
      <stop offset="82%" stop-color="{palette['brass_dark']}"/>
      <stop offset="100%" stop-color="{palette['brass_mid']}"/>
    </linearGradient>
    <linearGradient id="g_hi_plane" gradientUnits="userSpaceOnUse" x1="390" y1="420" x2="540" y2="630">
      <stop offset="0%" stop-color="{palette['brass_spec']}"/>
      <stop offset="100%" stop-color="{palette['brass_hi']}"/>
    </linearGradient>
    <linearGradient id="g_shade_plane" gradientUnits="userSpaceOnUse" x1="510" y1="430" x2="640" y2="650">
      <stop offset="0%" stop-color="{palette['brass_mid']}"/>
      <stop offset="65%" stop-color="{palette['brass_dark']}"/>
      <stop offset="100%" stop-color="{palette['brass_deep']}"/>
    </linearGradient>
    <linearGradient id="g_leaf_lit" gradientUnits="userSpaceOnUse" x1="450" y1="330" x2="550" y2="415">
      <stop offset="0%" stop-color="{palette['brass_spec']}"/>
      <stop offset="55%" stop-color="{palette['brass_hi']}"/>
      <stop offset="100%" stop-color="{palette['brass_warm']}"/>
    </linearGradient>
    <linearGradient id="g_leaf_shade" gradientUnits="userSpaceOnUse" x1="485" y1="335" x2="575" y2="420">
      <stop offset="0%" stop-color="{palette['brass_mid']}"/>
      <stop offset="65%" stop-color="{palette['brass_dark']}"/>
      <stop offset="100%" stop-color="{palette['brass_deep']}"/>
    </linearGradient>
    <linearGradient id="g_terracotta" gradientUnits="userSpaceOnUse" x1="340" y1="340" x2="690" y2="690">
      <stop offset="0%" stop-color="{palette['terracotta_dark']}"/>
      <stop offset="48%" stop-color="{palette['terracotta_mid']}"/>
      <stop offset="100%" stop-color="{palette['terracotta_hi']}"/>
    </linearGradient>
  </defs>

  <g id="coin-bezel">
    <path fill="url(#g_coin_wall)" d="{coin_wall}"/>
    <path fill="url(#g_edge_catch)" d="{outer_edge_catch}"/>
    <path fill="url(#g_crown_out)" d="{outer_crown}"/>
    <path fill="url(#g_groove)" d="{groove_ring}"/>
    <path fill="{palette['brass_deep']}" d="{groove_floor}"/>
    <path fill="url(#g_inner_bevel)" d="{inner_bevel}"/>
  </g>

  <g id="enamel-field">
    <path fill="{palette['enamel_shadow']}" d="{enamel_shadow_wall}"/>
    <path fill="url(#g_enamel_outer)" d="{enamel_pool}"/>{inlay_paths}
    <path fill="{palette['enamel_shadow']}" fill-rule="evenodd" d="{inner_ring_cast_sh}"/>
    <path fill="{palette['enamel_shadow']}" d="{basin_shadow}"/>
    <path fill="url(#g_enamel_basin)" d="{basin_pool}"/>
  </g>

  <g id="inner-collar">
    <path fill="{palette['brass_deep']}" fill-rule="evenodd" d="{inner_ring_bevel_bot}"/>
    <path fill="{palette['brass_spec']}" fill-rule="evenodd" d="{inner_ring_bevel_top}"/>
    <path fill="url(#g_ring_face)" fill-rule="evenodd" d="{inner_ring_face}"/>
    <path fill="{palette['brass_spec']}" fill-opacity="0.55" fill-rule="evenodd" d="{inner_ring_ridge}"/>{sovereign_step_xml}
  </g>

  <g id="typography">
    <path fill="{palette['enamel_shadow']}" fill-rule="evenodd" d="{top_cast} {bot_cast}"/>
    <path fill="{palette['brass_deep']}" fill-rule="evenodd" d="{top_extrude} {bot_extrude}"/>
    <path fill="{palette['brass_spec']}" fill-rule="evenodd" d="{top_hi} {bot_hi}"/>
    <path fill="url(#g_emboss)" fill-rule="evenodd" d="{top_face} {bot_face}"/>
  </g>

  <g id="compass-studs">
    <path fill="{palette['enamel_shadow']}" d="{st_l_sh['full']} {st_r_sh['full']}"/>
    <path fill="{palette['brass_deep']}" d="{st_l_ex['full']} {st_r_ex['full']}"/>
    <path fill="{palette['brass_spec']}" d="{st_l['tl']} {st_r['tl']}"/>
    <path fill="{palette['brass_warm']}" d="{st_l['tr']} {st_r['tr']}"/>
    <path fill="{palette['brass_mid']}" d="{st_l['bl']} {st_r['bl']}"/>
    <path fill="{palette['brass_dark']}" d="{st_l['br']} {st_r['br']}"/>
  </g>

  <g id="central-emblem">
    <path fill="{palette['enamel_shadow']}" d="{em_sh['full']}"/>
    <path fill="{palette['brass_deep']}" d="{em_ex['full']}"/>
    <path fill="{palette['brass_spec']}" d="{em_rim_hi['full']}"/>
    <path fill="url(#g_uruli_lathe)" d="{em['full']}"/>
    <path fill="url(#g_hi_plane)" d="{em['lit']}"/>
    <path fill="url(#g_shade_plane)" d="{em['shade']}"/>
    <path fill="{palette['brass_warm']}" d="{em['bounce']}"/>
    <path fill="url(#g_leaf_lit)" d="{leaf_c[1]} {leaf_l[1]} {leaf_r[1]}"/>
    <path fill="url(#g_leaf_shade)" d="{leaf_c[2]} {leaf_l[2]} {leaf_r[2]}"/>
    <path fill="{palette['brass_spec']}" d="{leaf_c[3]} {leaf_l[3]} {leaf_r[3]}"/>
  </g>
</svg>
"""


def build_flat_master():
    """Pure 1-color flat vector master (zero gradients, zero shadows) for print/favicon verification."""
    cx, cy = 512.0, 512.0
    outer_ring = ring_path(cx, cy, 460.0, 390.0)
    inner_ring = ring_path(cx, cy, 230.0, 212.0)
    top_face, _ = build_caps_arc("TRIYAAN’S", cx, cy, 310.0, 0.72, tracking=20.0, top=True)
    bot_face, _ = build_caps_arc("FOOD COURT", cx, cy, 310.0, 0.61, tracking=24.0, top=False)
    st_l = faceted_diamond_stud(cx - 310.0, cy, 19.0, 25.0)["full"]
    st_r = faceted_diamond_stud(cx + 310.0, cy, 19.0, 25.0)["full"]
    em = build_central_emblem(cx, cy, s=1.0)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024" role="img" aria-labelledby="title">
  <title id="title">Triyaan's Food Court — Flat 1-Color Medallion Master</title>
  <g id="symbol">
    <path fill="#141413" fill-rule="evenodd" d="{outer_ring} {inner_ring} {top_face} {bot_face} {st_l} {st_r} {em['full']}"/>
  </g>
</svg>
"""


def main():
    os.makedirs(ITER_DIR, exist_ok=True)
    os.makedirs(SHEET_DIR, exist_ok=True)

    pal_a = {
        "wall_top": "#6B4514", "wall_mid": "#3D2407", "wall_bounce": "#986927", "wall_deep": "#241403",
        "brass_spec": "#FCF4DC", "brass_hi": "#EAD08C", "brass_warm": "#D5A44E",
        "brass_mid": "#B47F2B", "brass_dark": "#7B4E12", "brass_deep": "#482B06",
        "enamel_hi": "#1B523B", "enamel_mid": "#0D2D20", "enamel_deep": "#05160F",
        "basin_hi": "#205D43", "basin_mid": "#0C2A1E", "basin_deep": "#04130C",
        "enamel_shadow": "#020D08", "enamel_track": "#061911",
        "terracotta_dark": "#7A341D", "terracotta_mid": "#B85535", "terracotta_hi": "#D97757",
    }

    pal_b = {
        "wall_top": "#704A1B", "wall_mid": "#3B2409", "wall_bounce": "#A37435", "wall_deep": "#211303",
        "brass_spec": "#FDF7E7", "brass_hi": "#EED79B", "brass_warm": "#D2A152",
        "brass_mid": "#B27E31", "brass_dark": "#734912", "brass_deep": "#422706",
        "enamel_hi": "#163F30", "enamel_mid": "#0B2219", "enamel_deep": "#05120D",
        "basin_hi": "#1A4837", "basin_mid": "#0A1F17", "basin_deep": "#040F0A",
        "enamel_shadow": "#020A07", "enamel_track": "#061510",
        "terracotta_dark": "#742E18", "terracotta_mid": "#C25937", "terracotta_hi": "#DF8260",
    }

    pal_c = {
        "wall_top": "#664212", "wall_mid": "#382206", "wall_bounce": "#946728", "wall_deep": "#1E1102",
        "brass_spec": "#FAF2D8", "brass_hi": "#E6C77B", "brass_warm": "#CC9842",
        "brass_mid": "#B07C2B", "brass_dark": "#6E460F", "brass_deep": "#3F2505",
        "enamel_hi": "#174A38", "enamel_mid": "#0A271D", "enamel_deep": "#04130E",
        "basin_hi": "#1E5843", "basin_mid": "#09241A", "basin_deep": "#03100B",
        "enamel_shadow": "#020B07", "enamel_track": "#051710",
        "terracotta_dark": "#7A341D", "terracotta_mid": "#B85535", "terracotta_hi": "#D97757",
    }

    files = {
        "v2-a-heritage-emerald.svg": _render_coin_svg(
            "Triyaan's Food Court — Heritage Emerald & Champagne Brass Coin (v2-A)", pal_a,
            has_terracotta_inlay=False, has_sovereign_milled=False
        ),
        "v2-b-claude-terracotta-inlay.svg": _render_coin_svg(
            "Triyaan's Food Court — Claude Editorial Emerald & Terracotta Cloisonné Coin (v2-B)", pal_b,
            has_terracotta_inlay=True, has_sovereign_milled=False
        ),
        "v2-c-sovereign-milled.svg": _render_coin_svg(
            "Triyaan's Food Court — Sovereign Milled-Edge & Stepped Bezel Coin (v2-C)", pal_c,
            has_terracotta_inlay=False, has_sovereign_milled=True
        ),
        "v2-flat-master.svg": build_flat_master(),
    }

    for name, content in files.items():
        path = os.path.join(ITER_DIR, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        print("Wrote", path)


if __name__ == "__main__":
    main()
