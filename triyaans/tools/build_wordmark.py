#!/usr/bin/env python3
"""Triyaans wordmark — custom geometric letterforms as paths (no live text).

Grid (256 canvas): baseline 184, x-height top 136 (xH 48u), cap top 72, stem 16u,
horizontals 14u, round overshoot 1.5u. Rhythm follows the spoken word TRI-yaans:
a heavy T carrying the stress, then a light geometric lowercase run.

Arc helper A() takes BOTH endpoints explicitly: SVG arcs are defined by endpoints, and
a 180-degree turn has coincident endpoints, which silently degenerates. Never derive.
"""
import math, sys

def pt(cx, cy, r, deg):
    return (cx + r * math.cos(math.radians(deg)), cy - r * math.sin(math.radians(deg)))

def _large(cx, cy, r, a0, a1, sweep):
    """large-arc flag = 1 when the arc actually travelled is the major one.
    On this y-down canvas sweep=1 travels clockwise = decreasing angle, sweep=0 counter-clockwise
    = increasing angle. So the travelled sweep must be derived from the direction, not |a1-a0|."""
    delta = (a0 - a1) if sweep == 1 else (a1 - a0)
    delta %= 360.0
    return 1 if delta > 180 else 0

def A(cx, cy, r, a0, a1, sweep):
    """Arc of circle (cx,cy,r) from angle a0 to a1 (deg; 0 = right, CCW positive, y-down).
    Endpoints come from the angles, so a 180-degree turn never degenerates."""
    x0, y0 = pt(cx, cy, r, a0)
    x1, y1 = pt(cx, cy, r, a1)
    assert (abs(x0 - x1) > 1e-6 or abs(y0 - y1) > 1e-6), f"degenerate arc {cx},{cy},{r},{a0},{a1}"
    return f"M {x0:.2f} {y0:.2f} A {r:.2f} {r:.2f} 0 {_large(cx,cy,r,a0,a1,sweep)} {sweep} {x1:.2f} {y1:.2f}"

def arc(cx, cy, r, a0, a1, sweep):
    """Same as A() but without the leading M (continues the current subpath)."""
    x1, y1 = pt(cx, cy, r, a1)
    return f"A {r:.2f} {r:.2f} 0 {_large(cx,cy,r,a0,a1,sweep)} {sweep} {x1:.2f} {y1:.2f}"

def circle(cx, cy, r):
    return (f"M {cx - r:.2f} {cy:.2f} A {r:.2f} {r:.2f} 0 1 1 {cx + r:.2f} {cy:.2f} "
            f"A {r:.2f} {r:.2f} 0 1 1 {cx - r:.2f} {cy:.2f} Z")

paths, eor = [], []
def add(d, evenodd=False):
    paths.append(d); eor.append(evenodd)

# --- T : cap bar 112 x 32, stem 30 (carries the TRI- stress)
add("M16 72 H128 V104 H87 V184 H57 V104 H16 Z")

# --- r : 16u stem + quarter-arc shoulder, flat-cut terminal
add("M152 136 H168 V152 C177 141 190 133 208 133 V157 C189 160 168 168 168 188 H152 Z")

# --- i : 26u tittle on the cap band (echoes the ember motif used in the symbols)
add(circle(240, 84, 13) + " M232 136 H248 V184 H232 Z")

# --- y : straight diagonals, flat-cut descender
add("M272 136 H288 L304 172 L320 136 H336 L306 206 H288 L298 184 Z")

# --- a x2 : geometric ring (R24 / hole r12) open at the stem + 16u stem
for cx in (392, 480):
    add(A(cx, 160, 24, 60, -60, 1) + " Z " + A(cx, 160, 12, 60, -60, 0) + " Z " +
        f"M {cx + 12:.0f} 136 H {cx + 28:.0f} V 184 H {cx + 12:.0f} Z", True)

# --- n : two 16u stems + semicircular shoulder (outer R24 / inner R8)
cx = 560
add(f"M 520 184 V 136 H 536 V 160 {arc(cx, 160, 24, 180, 0, 1)} V 184 H 568 V 160 "
    f"{arc(cx, 160, 8, 180, 0, 1)} V 184 Z")

# --- s : constant-width (16u) spine from two semicircle bands, flat-cut terminals.
#     upper band centre (648,148) R24/r8 opens RIGHT; lower band centre (648,172) R24/r8 opens LEFT.
#     Each band = annulus half (outer arc + inner arc reversed) -> real hole, no fake knockout.
def half_band(cx, cy, R, r, bulge):
    """bulge=-1: C opens right (bulges left). bulge=+1: C opens left (bulges right)."""
    if bulge < 0:
        return (A(cx, cy, R, 90, -90, 0) + f" L {pt(cx,cy,r,-90)[0]:.2f} {pt(cx,cy,r,-90)[1]:.2f} "
                + arc(cx, cy, r, -90, 90, 1) + " Z")
    return (A(cx, cy, R, -90, 90, 0) + f" L {pt(cx,cy,r,90)[0]:.2f} {pt(cx,cy,r,90)[1]:.2f} "
            + arc(cx, cy, r, 90, -90, 1) + " Z")
add(half_band(648, 148, 24, 8, -1) + " " + half_band(648, 172, 24, 8, 1))

W = 704
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 256" width="{W}" height="256" '
       'role="img" aria-labelledby="t">\n  <title id="t">Triyaans wordmark</title>\n'
       '  <g id="wordmark" fill="#111111">\n')
for d, e in zip(paths, eor):
    svg += f'    <path{" fill-rule=\"evenodd\"" if e else ""} d="{d}"/>\n'
svg += "  </g>\n</svg>\n"

out = sys.argv[1] if len(sys.argv) > 1 else "wordmark.svg"
open(out, "w").write(svg)
print("wrote", out, "| paths:", len(paths))
