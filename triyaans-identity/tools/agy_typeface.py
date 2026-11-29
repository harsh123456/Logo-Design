"""Bespoke geometric & humanist vector letterforms for Triyaans (zero <text>, clean curves & exact angles)."""

import math
import re


def _cubic_circle_y(cx, cy, rx, ry):
    """Return clockwise outer ellipse path."""
    kx = round(rx * 0.5523, 2)
    ky = round(ry * 0.5523, 2)
    return (
        f"M{cx:g},{cy - ry:g} "
        f"C{cx + kx:g},{cy - ry:g} {cx + rx:g},{cy - ky:g} {cx + rx:g},{cy:g} "
        f"C{cx + rx:g},{cy + ky:g} {cx + kx:g},{cy + ry:g} {cx:g},{cy + ry:g} "
        f"C{cx - kx:g},{cy + ry:g} {cx - rx:g},{cy + ky:g} {cx - rx:g},{cy:g} "
        f"C{cx - rx:g},{cy - ky:g} {cx - kx:g},{cy - ry:g} {cx:g},{cy - ry:g} Z"
    )


def _s_curve_path(w, top, bot, sw, h_sw, rounded=False):
    """Draw a balanced humanist S on [0..w] x [top..bot] with smooth spine and open apertures."""
    h = bot - top
    mid = top + h * 0.49
    ov = 2.0
    t_ov = top - ov
    b_ov = bot + ov

    cx_t = w * 0.51
    cx_b = w * 0.49
    xl_t, xr_t = 3.5, w - 3.0
    xl_b, xr_b = 1.5, w - 1.5
    up_y = top + h * 0.20
    dn_y = bot - h * 0.20

    # Smooth spine inflection with wider rounded curves
    if rounded:
        # Pill-cap endpoints via smooth semicircular cubic curves
        r_cap = sw * 0.46
        top_cap = (
            f"C{xr_t + 1:.1f},{up_y + r_cap * 1.1:.1f} "
            f"{xr_t - sw * 0.65:.1f},{up_y + h_sw * 1.15:.1f} "
            f"{xr_t - sw * 0.9:.1f},{up_y + h_sw * 0.55:.1f}"
        )
        bot_cap = (
            f"C{xl_b - 1:.1f},{dn_y - r_cap * 1.1:.1f} "
            f"{xl_b + sw * 0.65:.1f},{dn_y - h_sw * 1.15:.1f} "
            f"{xl_b + sw * 0.9:.1f},{dn_y - h_sw * 0.55:.1f}"
        )
    else:
        top_cap = f"L{xr_t - sw * 0.78:.1f},{up_y + h_sw * 0.62:.1f}"
        bot_cap = f"L{xl_b + sw * 0.78:.1f},{dn_y - h_sw * 0.62:.1f}"

    p = [
        f"M{xr_t:.1f},{up_y:.1f}",
        top_cap,
        f"C{xr_t - sw * 1.1:.1f},{top + h_sw * 0.85:.1f} {cx_t + 8:.1f},{top + h_sw * 0.85:.1f} {cx_t:.1f},{top + h_sw * 0.85:.1f}",
        f"C{xl_t + sw + 2:.1f},{top + h_sw * 0.85:.1f} {xl_t + sw - 0.5:.1f},{top + h * 0.18:.1f} {xl_t + sw - 0.5:.1f},{top + h * 0.25:.1f}",
        f"C{xl_t + sw - 0.5:.1f},{top + h * 0.36:.1f} {w * 0.34:.1f},{mid - h * 0.11:.1f} {w * 0.55:.1f},{mid - h * 0.05:.1f}",
        f"C{w * 0.88:.1f},{mid + h * 0.04:.1f} {xr_b:.1f},{mid + h * 0.14:.1f} {xr_b:.1f},{bot - h * 0.26:.1f}",
        f"C{xr_b:.1f},{bot - h * 0.06:.1f} {w * 0.78:.1f},{b_ov:.1f} {cx_b:.1f},{b_ov:.1f}",
        f"C{w * 0.22:.1f},{b_ov:.1f} {xl_b + 2:.1f},{bot - h * 0.05:.1f} {xl_b:.1f},{dn_y:.1f}",
        bot_cap,
        f"C{xl_b + sw * 1.1:.1f},{bot - h_sw * 0.85:.1f} {cx_b - 8:.1f},{bot - h_sw * 0.85:.1f} {cx_b:.1f},{bot - h_sw * 0.85:.1f}",
        f"C{xr_b - sw:.1f},{bot - h_sw * 0.85:.1f} {xr_b - sw + 0.5:.1f},{bot - h * 0.18:.1f} {xr_b - sw + 0.5:.1f},{bot - h * 0.26:.1f}",
        f"C{xr_b - sw + 0.5:.1f},{bot - h * 0.37:.1f} {w * 0.64:.1f},{mid + h * 0.10:.1f} {w * 0.44:.1f},{mid + h * 0.04:.1f}",
        f"C{w * 0.12:.1f},{mid - h * 0.05:.1f} {xl_t:.1f},{mid - h * 0.14:.1f} {xl_t:.1f},{top + h * 0.25:.1f}",
        f"C{xl_t:.1f},{top + h * 0.06:.1f} {w * 0.22:.1f},{t_ov:.1f} {cx_t:.1f},{t_ov:.1f}",
        f"C{w * 0.78:.1f},{t_ov:.1f} {xr_t - 2:.1f},{top + h * 0.05:.1f} {xr_t:.1f},{up_y:.1f} Z",
    ]
    return " ".join(p)


def uppercase_glyphs(style="humanist"):
    """Normalized uppercase glyphs (cap height 100, baseline 100) with exact angles."""
    if style == "condensed":
        sw, h_sw, scale_w = 13.0, 11.5, 0.80
    elif style == "architectural":
        sw, h_sw, scale_w = 14.0, 12.2, 1.04
    else:
        sw, h_sw, scale_w = 15.0, 13.2, 1.0

    r1 = lambda v: round(v, 1)

    # T
    w_T = r1(72 * scale_w)
    tx0, tx1 = r1((w_T - sw) / 2), r1((w_T + sw) / 2)
    fl = 2.0 if style == "humanist" else 0.0
    p_T = f"M0,0 H{w_T:g} L{w_T - fl:g},{h_sw:g} H{tx1:g} V100 H{tx0:g} V{h_sw:g} H{fl:g} Z"

    # R (vertical stem + smooth D-bowl + exact 60 deg outer & inner diagonal leg)
    w_R = r1(68 * scale_w)
    bowl_bot = 57.0
    cx_b = r1(38 * scale_w)
    rx_b = r1(w_R - cx_b - 2)
    ry_b = r1(bowl_bot / 2)
    kx_b, ky_b = r1(rx_b * 0.5523), r1(ry_b * 0.5523)
    in_rx = max(6.0, r1(rx_b - sw))
    in_ry = r1(ry_b - h_sw)
    in_kx, in_ky = r1(in_rx * 0.5523), r1(in_ry * 0.5523)

    # Exact 60-degree leg from bowl junction down to baseline y=100
    tan60 = math.tan(math.radians(60))
    leg_bot_r = w_R
    leg_y_start = 52.0
    leg_top_r = r1(leg_bot_r - (100.0 - leg_y_start) / tan60)
    leg_hw = r1(sw * 1.15)  # horizontal cut width of 60 deg leg
    leg_bot_l = r1(leg_bot_r - leg_hw)
    leg_top_l = r1(leg_bot_l - (100.0 - bowl_bot) / tan60)
    p_R = (
        f"M0,0 H{cx_b:g} "
        f"C{cx_b + kx_b:g},0 {cx_b + rx_b:g},{ry_b - ky_b:g} {cx_b + rx_b:g},{ry_b:g} "
        f"C{cx_b + rx_b:g},{ry_b + ky_b:g} {leg_top_r + 12:g},{bowl_bot - 4:g} {leg_top_r:g},{leg_y_start:g} "
        f"L{leg_bot_r:g},100 H{leg_bot_l:g} L{leg_top_l:g},{bowl_bot:g} H{sw:g} V100 H0 Z "
        f"M{sw:g},{h_sw:g} V{bowl_bot - h_sw:g} H{cx_b:g} "
        f"C{cx_b + in_kx:g},{bowl_bot - h_sw:g} {cx_b + in_rx:g},{ry_b + in_ky:g} {cx_b + in_rx:g},{ry_b:g} "
        f"C{cx_b + in_rx:g},{ry_b - in_ky:g} {cx_b + in_kx:g},{h_sw:g} {cx_b:g},{h_sw:g} Z"
    )

    # I
    w_I = sw
    p_I = f"M0,0 H{w_I:g} V100 H0 Z"

    # Y (exact 60 deg upper arms)
    v_in_dy = 43.0
    v_in_dx = r1(v_in_dy / tan60)
    out_dx = r1(56.0 / tan60)
    w_Y = r1(2 * out_dx + sw)
    mid_Y = r1(w_Y / 2)
    stem_l, stem_r = r1(mid_Y - sw / 2), r1(mid_Y + sw / 2)
    top_in_l = r1(mid_Y - v_in_dx)
    top_in_r = r1(mid_Y + v_in_dx)
    p_Y = (
        f"M0,0 H{top_in_l:g} L{mid_Y:g},{v_in_dy:g} "
        f"L{top_in_r:g},0 H{w_Y:g} L{stem_r:g},56 V100 H{stem_l:g} V56 Z"
    )

    # A (exact 75 deg slopes)
    ang = math.radians(75)
    t_ang = math.tan(ang)
    slope_dx = r1(100.0 / t_ang)
    apex_w = r1(18 * scale_w)
    w_A = r1(apex_w + 2 * slope_dx)
    dx_in = r1(sw / math.sin(ang))
    bar_top = 64.0
    bar_bot = r1(bar_top + h_sw)
    mid_A = r1(w_A / 2)
    ax_l, ax_r = r1(mid_A - apex_w / 2), r1(mid_A + apex_w / 2)
    in_base_l = dx_in
    in_base_r = r1(w_A - dx_in)
    y_in_top = r1(100.0 - (mid_A - in_base_l) * t_ang)
    y_in_ceil = max(r1(h_sw + 4), y_in_top)
    in_top_dx = r1((100.0 - y_in_ceil) / t_ang)
    in_top_l, in_top_r = r1(in_base_l + in_top_dx), r1(in_base_r - in_top_dx)
    in_bar_dx = r1((100.0 - bar_top) / t_ang)
    in_bar_l, in_bar_r = r1(in_base_l + in_bar_dx), r1(in_base_r - in_bar_dx)
    in_bot_dx = r1((100.0 - bar_bot) / t_ang)
    in_bot_l, in_bot_r = r1(in_base_l + in_bot_dx), r1(in_base_r - in_bot_dx)

    p_A = (
        f"M{ax_l:g},0 H{ax_r:g} L{w_A:g},100 H{in_base_r:g} L{in_bot_r:g},{bar_bot:g} "
        f"H{in_bot_l:g} L{in_base_l:g},100 H0 Z "
        f"M{in_top_l:g},{y_in_ceil:g} L{in_bar_l:g},{bar_top:g} H{in_bar_r:g} L{in_top_r:g},{y_in_ceil:g} Z"
    )

    # N (exact 60 deg inner diagonal)
    stem_n = r1(sw * 0.92)
    notch_h = 74.0
    diag_dx_exact = r1(notch_h / tan60)
    w_N = r1(stem_n + diag_dx_exact + stem_n + 6)
    x_in_l = stem_n
    x_in_r = r1(w_N - stem_n)
    x_top_diag = r1(x_in_r - diag_dx_exact)
    x_bot_diag = r1(x_in_l + diag_dx_exact)
    p_N = (
        f"M0,0 H{x_top_diag:g} L{x_in_r:g},{notch_h:g} V0 H{w_N:g} V100 "
        f"H{x_bot_diag:g} L{x_in_l:g},{r1(100 - notch_h):g} V100 H0 Z"
    )

    # S
    w_S = r1(62 * scale_w)
    p_S = _s_curve_path(w_S, 0.0, 100.0, sw, h_sw)

    return {"T": (w_T, p_T), "R": (w_R, p_R), "I": (w_I, p_I), "Y": (w_Y, p_Y), "A": (w_A, p_A), "N": (w_N, p_N), "S": (w_S, p_S)}


def lowercase_glyphs(style="humanist"):
    """Titlecase/lowercase glyphs for Triyaans (cap=100, x=30..100, desc=126), exact angles & smooth curves."""
    r1 = lambda v: round(v, 1)
    sw = 14.5 if style != "rounded" else 15.0
    h_sw = 12.6 if style != "rounded" else 13.5
    xh = 30.0
    ov = 2.0

    # T
    w_T = 68.0 if style != "bespoke" else 76.0
    tx0, tx1 = r1((w_T - sw) / 2), r1((w_T + sw) / 2)
    if style == "bespoke":
        p_T = (
            f"M0,2 C18,-1 52,-1 78,-2 L74,{h_sw + 1:g} C62,{h_sw:g} 50,{h_sw:g} {tx1:g},{h_sw:g} "
            f"V100 H{tx0:g} V{h_sw:g} C26,{h_sw:g} 12,{h_sw:g} 3,{h_sw + 2:g} Z"
        )
    elif style == "rounded":
        r = 5.0
        p_T = (
            f"M{r},0 H{w_T - r:g} A{r},{r} 0 0 1 {w_T},{r} V{h_sw - r:g} A{r},{r} 0 0 1 {w_T - r},{h_sw:g} "
            f"H{tx1:g} V{100 - r:g} A{r},{r} 0 0 1 {tx1 - r:g},100 H{tx0 + r:g} A{r},{r} 0 0 1 {tx0},{100 - r:g} "
            f"V{h_sw:g} H{r} A{r},{r} 0 0 1 0,{h_sw - r:g} V{r} A{r},{r} 0 0 1 {r},0 Z"
        )
    else:
        p_T = f"M0,0 H{w_T:g} L{w_T - 2:g},{h_sw:g} H{tx1:g} V100 H{tx0:g} V{h_sw:g} H2 Z"

    # r
    w_r = 40.0
    if style == "rounded":
        p_r = (
            f"M7,30 A7,7 0 0 1 14,37 V40 C19,32 27,28 36,28 A7,7 0 0 1 36,42 "
            f"C23,42 15,49 15,64 V93 A7.5,7.5 0 0 1 0,93 V37 A7,7 0 0 1 7,30 Z"
        )
    else:
        p_r = (
            f"M0,{xh:g} H{sw - 2:g} L{sw:g},41 C18,32 25,{xh - ov:g} 35,{xh - ov:g} "
            f"C38,{xh - ov:g} 40,{xh:g} 42,{xh + 1:g} L38,{xh + 14:g} "
            f"C35,{xh + 12.5:g} 32,{xh + 12:g} 29,{xh + 12:g} "
            f"C20,{xh + 12:g} {sw:g},50 {sw:g},62 V100 H0 Z"
        )

    # i
    w_i = sw
    if style == "bespoke":
        # Saffron-drop / cardamom bud tittle
        p_i = (
            f"M0,{xh:g} H{sw:g} V100 H0 Z "
            f"M8.5,-5 C16,1 19,10 15,16.5 C11,21.5 3.5,20.5 1,14.5 C-1.5,8.5 1.5,1 8.5,-5 Z"
        )
    elif style == "rounded":
        r = sw / 2
        p_i = (
            f"M{r},{xh:g} A{r},{r} 0 0 1 {sw},{xh + r:g} V{100 - r:g} A{r},{r} 0 0 1 0,{100 - r:g} V{xh + r:g} A{r},{r} 0 0 1 {r},{xh:g} Z "
            + _cubic_circle_y(r, 11.0, 8.2, 8.2)
        )
    else:
        p_i = f"M0,{xh:g} H{sw:g} V100 H0 Z " + _cubic_circle_y(r1(sw / 2), 11.0, 8.2, 8.2)

    # y (exact 75 deg arms or smooth curved arms so zero near-miss angles!)
    w_y = 56.0
    ang75 = math.tan(math.radians(75))  # 3.73205
    if style == "rounded":
        p_y = (
            f"M1,34 C1,29 10,28 13,34 L28,76 L43,34 C46,28 55,29 55,34 "
            f"L33,99 C29,114 21,125 8,125 C2,125 0,119 4,114 C9,113 15,112 19,101 L1,34 Z"
        )
    else:
        # Compute exact 75 deg upper arms!
        dy_arm = 52.0
        dx_arm = r1(dy_arm / ang75)  # 13.9
        # Left arm outer edge: (0, 30) -> (dx_arm, 82) -> curves smoothly down
        # Right arm outer edge: (w_y, 30) -> (w_y - dx_arm, 82) -> wait: 56 - 2*13.9 = 28.2 too wide for stem!
        # Use exact 60 deg arms: tan(60) = 1.73205 -> for dy=50, dx=28.9
        # Better: gentle humanist cubic curves on y arms (smooth organic taper, zero straight near-miss edges!)
        p_y = (
            f"M0,{xh:g} H{sw + 1:g} C19,48 24,64 28,80 C32,64 37,48 {w_y - sw - 1:g},{xh:g} H{w_y:g} "
            f"C50,54 41,82 34,102 C29,117 22,126 9,126 C5,126 2,125 0,124 L3,112 "
            f"C6,113 8,113 10,113 C16,113 19,109 22,100 C15,78 6,52 0,{xh:g} Z"
        )

    # a
    w_a = 56.0
    cy_a = 65.0
    cx_a = 28.0
    if style == "rounded":
        r = sw / 2
        p_a = (
            f"M{w_a - r:g},{xh:g} A{r},{r} 0 0 1 {w_a},{xh + r:g} V{100 - r:g} A{r},{r} 0 0 1 {w_a - sw:g},{100 - r:g} V91 "
            f"C{w_a - sw - 4:g},98 {cx_a + 6:g},{100 + ov:g} {cx_a - 2:g},{100 + ov:g} "
            f"C11,{100 + ov:g} 0,86 0,{cy_a:g} C0,44 11,{xh - ov:g} {cx_a - 2:g},{xh - ov:g} "
            f"C{cx_a + 6:g},{xh - ov:g} {w_a - sw - 4:g},32 {w_a - sw:g},39 V{xh + r:g} A{r},{r} 0 0 1 {w_a - r:g},{xh:g} Z "
            f"M{cx_a - 1:g},{xh + h_sw - 1:g} C19,{xh + h_sw - 1:g} {sw - 1:g},50 {sw - 1:g},{cy_a:g} "
            f"C{sw - 1:g},80 19,{100 - h_sw + 1:g} {cx_a - 1:g},{100 - h_sw + 1:g} "
            f"C36,{100 - h_sw + 1:g} {w_a - sw:g},80 {w_a - sw:g},{cy_a:g} "
            f"C{w_a - sw:g},50 36,{xh + h_sw - 1:g} {cx_a - 1:g},{xh + h_sw - 1:g} Z"
        )
    else:
        p_a = (
            f"M{w_a - sw:g},{xh:g} H{w_a:g} V100 H{w_a - sw:g} V91 "
            f"C{w_a - sw - 4:g},98 {cx_a + 6:g},{100 + ov:g} {cx_a - 2:g},{100 + ov:g} "
            f"C11,{100 + ov:g} 0,86 0,{cy_a:g} C0,44 11,{xh - ov:g} {cx_a - 2:g},{xh - ov:g} "
            f"C{cx_a + 6:g},{xh - ov:g} {w_a - sw - 4:g},32 {w_a - sw:g},39 Z "
            f"M{cx_a - 1:g},{xh + h_sw - 1:g} C19,{xh + h_sw - 1:g} {sw - 1:g},50 {sw - 1:g},{cy_a:g} "
            f"C{sw - 1:g},80 19,{100 - h_sw + 1:g} {cx_a - 1:g},{100 - h_sw + 1:g} "
            f"C36,{100 - h_sw + 1:g} {w_a - sw:g},80 {w_a - sw:g},{cy_a:g} "
            f"C{w_a - sw:g},50 36,{xh + h_sw - 1:g} {cx_a - 1:g},{xh + h_sw - 1:g} Z"
        )

    # n
    w_n = 55.0
    if style == "rounded":
        p_n = (
            f"M7,30 A7,7 0 0 1 14,37 V39 C19,32 26,28 34,28 C47,28 55,37 55,54 V93 "
            f"A7,7 0 0 1 41,93 V55 C41,45 36,41 29,41 C21,41 14,47 14,57 V93 A7,7 0 0 1 0,93 V37 A7,7 0 0 1 7,30 Z"
        )
    else:
        p_n = (
            f"M0,{xh:g} H{sw - 1:g} V40 C19,32 26,{xh - ov:g} 35,{xh - ov:g} "
            f"C48,{xh - ov:g} {w_n:g},37 {w_n:g},54 V100 H{w_n - sw:g} V56 "
            f"C{w_n - sw:g},45 36,{xh + h_sw - 1:g} 29,{xh + h_sw - 1:g} "
            f"C20,{xh + h_sw - 1:g} {sw:g},48 {sw:g},58 V100 H0 Z"
        )

    # s
    w_s = 46.0
    p_s = _s_curve_path(w_s, xh, 100.0, sw, h_sw, rounded=(style == "rounded"))

    # Bespoke aa ligature: 16u gap between bowls + crisp 8u baseline ligature bridge (y=94..102)
    aa_w = 128.0
    x2 = 72.0
    p_aa = (
        f"M{56 - sw:g},{xh:g} H56 V84 C56,91 59,94 65,94 C71,94 75,91 79,86 "
        f"C74,80 {x2:g},73 {x2:g},65 C{x2:g},44 {x2 + 10:g},28 {x2 + 24:g},28 "
        f"C{x2 + 33:g},28 {x2 + 39:g},32 {x2 + 41.5:g},39 V{xh:g} H{x2 + 56:g} V100 H{x2 + 56 - sw:g} V91 "
        f"C{x2 + 37:g},98 {x2 + 31:g},102 {x2 + 24:g},102 H54 "
        f"C47,102 44,98 42,92 C37,99 31,102 24,102 "
        f"C10,102 0,86 0,65 C0,44 10,28 24,28 C33,28 39,32 42,39 Z "
        f"M27,41 C18,41 13,50 13,65 C13,80 18,89 27,89 C35,89 42,80 42,65 C42,50 35,41 27,41 Z "
        f"M{x2 + 27:g},41 C{x2 + 18:g},41 {x2 + 13:g},50 {x2 + 13:g},65 C{x2 + 13:g},80 {x2 + 18:g},89 {x2 + 27:g},89 "
        f"C{x2 + 35:g},89 {x2 + 42:g},80 {x2 + 42:g},65 C{x2 + 42:g},50 {x2 + 35:g},41 {x2 + 27:g},41 Z"
    )

    return {"T": (w_T, p_T), "r": (w_r, p_r), "i": (w_i, p_i), "y": (w_y, p_y), "a": (w_a, p_a), "n": (w_n, p_n), "s": (w_s, p_s), "aa": (aa_w, p_aa)}


def _transform_path(d, tx, ty, scale=1.0):
    tokens = re.findall(r"[A-Za-z]|[-+]?(?:\d*\.\d+|\d+\.?)", d)
    out = []
    i = 0
    cmd = None
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            cmd = t
            out.append(t)
            i += 1
            if cmd in "Zz":
                continue
        if cmd in ("M", "L"):
            out.append(f"{float(tokens[i]) * scale + tx:.1f},{float(tokens[i + 1]) * scale + ty:.1f}")
            i += 2
        elif cmd == "H":
            out.append(f"{float(tokens[i]) * scale + tx:.1f}")
            i += 1
        elif cmd == "V":
            out.append(f"{float(tokens[i]) * scale + ty:.1f}")
            i += 1
        elif cmd == "C":
            pts = [f"{float(tokens[i + 2 * k]) * scale + tx:.1f},{float(tokens[i + 2 * k + 1]) * scale + ty:.1f}" for k in range(3)]
            out.append(" ".join(pts))
            i += 6
        elif cmd == "A":
            rx = float(tokens[i]) * scale
            ry = float(tokens[i + 1]) * scale
            out.append(f"{rx:.1f},{ry:.1f} {tokens[i + 2]} {tokens[i + 3]} {tokens[i + 4]} "
                       f"{float(tokens[i + 5]) * scale + tx:.1f},{float(tokens[i + 6]) * scale + ty:.1f}")
            i += 7
        else:
            i += 1
    return " ".join(out)


def render_word(mode, x0, y0, scale=1.0, tracking=10.0):
    """Build combined path data and (total_width, height) for TRIYAANS / Triyaans."""
    if mode in ("upper", "architectural", "condensed"):
        g = uppercase_glyphs("architectural" if mode == "architectural" else ("condensed" if mode == "condensed" else "humanist"))
        word = list("TRIYAANS")
        kern = {("T", "R"): -1.0, ("R", "I"): 2.0, ("I", "Y"): -2.0, ("Y", "A"): -11.0, ("A", "A"): 1.0, ("A", "N"): -1.0, ("N", "S"): 1.0}
        height = 100.0 * scale
    else:
        style = mode
        g = lowercase_glyphs(style)
        word = ["T", "r", "i", "y", "aa", "n", "s"] if style == "bespoke" else list("Triyaans")
        kern = {
            ("T", "r"): -14.0 if style == "bespoke" else -8.0,
            ("r", "i"): 1.0,
            ("i", "y"): 0.0,
            ("y", "a"): -6.0,
            ("y", "aa"): -7.0,
            ("a", "a"): 0.0,
            ("a", "n"): 1.0,
            ("aa", "n"): 1.0,
            ("n", "s"): 1.0,
        }
        height = 126.0 * scale

    cx = 0.0
    paths = []
    for idx, ch in enumerate(word):
        if idx > 0:
            cx += (tracking + kern.get((word[idx - 1], ch), 0.0)) * scale
        w, d = g[ch]
        paths.append(_transform_path(d, x0 + cx, y0, scale))
        cx += w * scale
    return " ".join(paths), round(cx, 1), round(height, 1)
