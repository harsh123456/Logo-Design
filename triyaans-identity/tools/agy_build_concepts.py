"""Build all 8 Triyaans logo concepts (v2 refined) in pure black SVG."""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agy_typeface as typeface  # noqa: E402


INK = "#111111"


def wrap_svg(w, h, title, body, fill=None):
    f_attr = f' fill="{fill}"' if fill else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-labelledby="title"{f_attr}>\n'
        f'  <title id="title">{title}</title>\n'
        f'{body}\n'
        f'</svg>\n'
    )


def make_lockup(symbol_body, word_mode, title, sym_scale=0.78, gap=36, word_scale=0.82, tracking=12.0, canvas_h=256):
    """Compose a 256-high horizontal lockup combining a 256x256 symbol + outlined wordmark."""
    sym_size = round(256 * sym_scale, 1)
    sym_x = 20.0
    sym_y = round((canvas_h - sym_size) / 2, 1)

    word_x = round(sym_x + sym_size + gap, 1)
    cap_h = 100.0 * word_scale
    word_y = round((canvas_h - cap_h) / 2 - 2.0, 1)
    d_word, w_word, _ = typeface.render_word(word_mode, word_x, word_y, scale=word_scale, tracking=tracking)

    total_w = int(math.ceil(word_x + w_word + 24.0))
    body = (
        f'  <g id="symbol" transform="translate({sym_x:g},{sym_y:g}) scale({sym_scale:g})">\n'
        f'{symbol_body}\n'
        f'  </g>\n'
        f'  <g id="wordmark">\n'
        f'    <path fill="{INK}" fill-rule="evenodd" d="{d_word}"/>\n'
        f'  </g>'
    )
    return wrap_svg(total_w, canvas_h, title, body)


# ---------------------------------------------------------------------------
# Concept 1: Geometric Emblem / Pictorial + Wordmark — "Uruli Triad"
# ---------------------------------------------------------------------------
def concept_01_symbol():
    def petal(cx, base_y, tip_y, hw, ang_deg=0.0, dx_shift=0.0, dy_shift=0.0):
        mid_y = tip_y + (base_y - tip_y) * 0.62
        local = [
            (cx, tip_y),
            (cx + hw * 0.92, tip_y + (base_y - tip_y) * 0.36),
            (cx + hw * 1.12, mid_y),
            (cx, base_y),
            (cx - hw * 1.12, mid_y),
            (cx - hw * 0.92, tip_y + (base_y - tip_y) * 0.36),
        ]
        a = math.radians(ang_deg)
        ca, sa = math.cos(a), math.sin(a)
        rot = []
        for x, y in local:
            dx, dy = x - 128.0, y - 118.0
            rot.append((128.0 + dx * ca - dy * sa + dx_shift, 118.0 + dx * sa + dy * ca + dy_shift))
        p0, c1, c2, p3, c4, c5 = rot
        return (
            f"M{p0[0]:.1f},{p0[1]:.1f} "
            f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f} "
            f"C{c4[0]:.1f},{c4[1]:.1f} {c5[0]:.1f},{c5[1]:.1f} {p0[0]:.1f},{p0[1]:.1f} Z"
        )

    # Clear 8-10u white spacing between all three spice-flame petals
    p_center = petal(128.0, 102.0, 20.0, 19.5, 0.0, 0.0, 0.0)
    p_left = petal(128.0, 102.0, 34.0, 16.5, -30.0, -14.0, 3.0)
    p_right = petal(128.0, 102.0, 34.0, 16.5, 30.0, 14.0, 3.0)

    # Turned-rim Uruli rim band (y=124..142) + smooth rounded bowl + grounded foot
    rim = (
        "M38,124 H218 C227,124 232,128 232,133 C232,138 227,142 218,142 "
        "C213,142 208,140 205,138 H51 C48,140 43,142 38,142 "
        "C29,142 24,138 24,133 C24,128 29,124 38,124 Z"
    )
    bowl = (
        "M42,152 H214 C214,192 192,216 168,222 L171,229 C172,232 170,234 166,234 "
        "H90 C86,234 84,232 85,229 L88,222 C64,216 42,192 42,152 Z"
    )
    return f'    <path fill="{INK}" d="{p_center} {p_left} {p_right} {rim} {bowl}"/>'


# ---------------------------------------------------------------------------
# Concept 2: Negative-Space / Dual-Meaning Mark — "Spice-Cut T"
# ---------------------------------------------------------------------------
def concept_02_symbol():
    # Bold iconic geometric T (rounded warm corners rx=10) with an unmistakable
    # organic S-curved South Indian spice-flame / curry-leaf carved in negative space!
    # Curving tip sweeps gently toward the right wing (eliminates static necktie symmetry!).
    r = 10.0
    t_outer = (
        f"M{30 + r:g},30 H{226 - r:g} A{r:g},{r:g} 0 0 1 226,{30 + r:g} V{84 - r:g} "
        f"A{r:g},{r:g} 0 0 1 {226 - r:g},84 H184 C177,84 174,88 174,95 V{226 - r:g} "
        f"A{r:g},{r:g} 0 0 1 {174 - r:g},226 H{82 + r:g} A{r:g},{r:g} 0 0 1 82,{226 - r:g} "
        f"V95 C82,88 79,84 72,84 H{30 + r:g} A{r:g},{r:g} 0 0 1 30,{84 - r:g} "
        f"V{30 + r:g} A{r:g},{r:g} 0 0 1 {30 + r:g},30 Z"
    )
    # Asymmetric curved flame-leaf cutout inside T: curved flame tip reaches cleanly toward (154, 46),
    # plump belly fills pillar (102..154), tapered base anchors at (126, 200)
    spice_cut = (
        "M154,46 "
        "C150,74 156,108 156,138 "
        "C156,168 143,188 125,202 "
        "C108,186 98,162 100,130 "
        "C102,92 124,62 154,46 Z"
    )
    return f'    <path fill="{INK}" fill-rule="evenodd" d="{t_outer} {spice_cut}"/>'


# ---------------------------------------------------------------------------
# Concept 3: Custom Lettermark / Monogram — "TR Vessel Monogram"
# ---------------------------------------------------------------------------
def concept_03_symbol():
    # Bold interlocking T + R (30u limb weight, 16u channel, EXACT 60 deg bevels & leg!)
    tan60 = math.tan(math.radians(60))
    dx60 = round(30.0 / tan60, 1)  # 17.3
    # T canopy spans x=24..222, y=32..62 with exact 60 deg chamfered outer tips
    t_part = f"M{24 + dx60:g},32 H222 L{222 - dx60:g},62 H106 V224 H76 V62 H24 Z"

    # R nested cleanly beneath T canopy (starts x=122, y=78 -> 16u gap!)
    # Exact 60 deg diagonal leg on BOTH outer & inner edges!
    leg_bot_r = 228.0
    leg_bot_l = 193.0  # 35u horizontal cut -> perp width = 35 * sin(60) = 30.3u (matches 30u stem!)
    leg_top_y = 148.0
    leg_top_r = round(leg_bot_r - (224.0 - leg_top_y) / tan60, 1)  # 184.1
    leg_in_y = 156.0
    leg_top_l = round(leg_bot_l - (224.0 - leg_in_y) / tan60, 1)  # 153.7

    r_outer = (
        f"M122,78 H178 "
        f"C208,78 228,94 228,118 C228,136 212,146 {leg_top_r:g},{leg_top_y:g} "
        f"L{leg_bot_r:g},224 H{leg_bot_l:g} L{leg_top_l:g},{leg_in_y:g} H152 V224 H122 Z"
    )
    # Cup/bowl-inspired counter inside R (curved bottom belly like a brass cup)
    r_hole = (
        "M152,102 H184 C194,102 199,107 199,115 C199,126 190,134 175,134 H164 "
        "C156,134 152,130 152,124 Z"
    )
    return f'    <path fill="{INK}" fill-rule="evenodd" d="{t_part} {r_outer} {r_hole}"/>'


# ---------------------------------------------------------------------------
# Concept 4: Bespoke Wordmark / Typographic Ligature — "Triyaans Ligature"
# ---------------------------------------------------------------------------
def concept_04_wordmark():
    x0, y0 = 32.0, 58.0
    d_placed, w_placed, _ = typeface.render_word("bespoke", x0, y0, scale=1.18, tracking=8.5)
    total_w = int(math.ceil(w_placed + 2 * x0))
    body = f'  <g id="wordmark">\n    <path fill="{INK}" fill-rule="evenodd" d="{d_placed}"/>\n  </g>'
    return wrap_svg(total_w, 256, "Triyaans bespoke wordmark", body)


def concept_04_icon():
    # Compact 256x256 "Ti" saffron-drop ligature extracted from the bespoke wordmark!
    # Sweeping T canopy sheltering the short i stem + saffron-drop tittle
    t_path = (
        "M26,42 C74,34 166,34 230,32 C226,48 222,60 216,68 "
        "C184,66 154,66 122,66 V222 H90 V66 C66,66 44,68 32,72 C29,62 27,52 26,42 Z"
    )
    i_stem = "M154,132 H186 V222 H154 Z"
    drop = "M171,76 C188,89 194,108 184,121 C174,133 156,130 150,116 C144,102 154,87 171,76 Z"
    return f'    <path fill="{INK}" d="{t_path} {i_stem} {drop}"/>'


# ---------------------------------------------------------------------------
# Concept 5: Heritage Stamp / Seal / Badge Lockup — "Ashta Brass Seal"
# ---------------------------------------------------------------------------
def concept_05_symbol():
    # Simplified small-size Chettinad star-octagon seal with bold T + grounded bowl (no tiny text!)
    cx, cy = 128.0, 128.0
    pts_outer = []
    for k in range(16):
        ang = math.radians(k * 22.5 - 90.0)
        r = 114.0 if k % 2 == 0 else 96.0
        pts_outer.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    star_outer = [f"M{pts_outer[15][0]:.1f},{pts_outer[15][1]:.1f}"]
    for k in range(0, 16, 2):
        peak = pts_outer[k]
        nxt_val = pts_outer[(k + 1) % 16]
        star_outer.append(f"Q{peak[0]:.1f},{peak[1]:.1f} {nxt_val[0]:.1f},{nxt_val[1]:.1f}")
    star_outer.append("Z")

    r_in = 76.0
    k = round(r_in * 0.5523, 1)
    inner_void = (
        f"M{cx},{cy - r_in:.1f} "
        f"C{cx + k:.1f},{cy - r_in:.1f} {cx + r_in:.1f},{cy - k:.1f} {cx + r_in:.1f},{cy:.1f} "
        f"C{cx + r_in:.1f},{cy + k:.1f} {cx + k:.1f},{cy + r_in:.1f} {cx},{cy + r_in:.1f} "
        f"C{cx - k:.1f},{cy + r_in:.1f} {cx - r_in:.1f},{cy + k:.1f} {cx - r_in:.1f},{cy:.1f} "
        f"C{cx - r_in:.1f},{cy - k:.1f} {cx - k:.1f},{cy - r_in:.1f} {cx},{cy - r_in:.1f} Z"
    )
    center_t = (
        "M84,82 H172 V102 H140 V158 H116 V102 H84 Z "
        "M86,166 H170 C166,184 148,194 128,194 C108,194 90,184 86,166 Z"
    )
    return f'    <path fill="{INK}" fill-rule="evenodd" d="{" ".join(star_outer)} {inner_void} {center_t}"/>'


def concept_05_lockup():
    # Heritage Seal Badge Lockup on 320x256:
    # Split the 8-pointed star-octagon seal cleanly into upper & lower crescents (leaving a clear band gap
    # at y=92..164!) so the horizontal ribbon banner + knocked-out TRIYAANS never overlaps the ring behind!
    W, H = 320, 256
    cx, cy = 160.0, 128.0
    pts_outer = []
    for k in range(16):
        ang = math.radians(k * 22.5 - 90.0)
        r = 114.0 if k % 2 == 0 else 96.0
        pts_outer.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))

    # Build top arc & bottom arc of the star-octagon ring cleanly!
    # Wait: an effortless pure-vector way without clipPath: construct upper half-ring (y<=90) and lower half-ring (y>=166)!
    # Notice k=13..15,0..3 are top half (angles -157.5 to -22.5 deg), k=5..11 are bottom half (22.5 to 157.5 deg)!
    # Even cleaner: let's find exact y on outer & inner radii at y=90 and y=166!
    # At y = 90 (dy = -38 from 128): inner r=82 -> dx_in = sqrt(82^2 - 38^2) = 72.7 -> x = 87.3, 232.7
    # Outer valley at k=3 (angle -22.5 deg): y = 128 - 96*sin(22.5) = 91.3! x = 160 + 96*cos(22.5) = 248.7!
    # Outer valley at k=13 (angle -157.5 deg): y = 91.3, x = 71.3!
    # Outer valley at k=5 (angle +22.5 deg): y = 164.7, x = 248.7!
    # Outer valley at k=11 (angle +157.5 deg): y = 164.7, x = 71.3!
    # THAT'S MAGIC!! The valleys k=3,13 sit RIGHT AT y=91.3 and k=5,11 sit RIGHT AT y=164.7!!
    r_in = 82.0
    dy_cap = abs(pts_outer[3][1] - cy)  # 36.7
    dx_in = round(math.sqrt(r_in * r_in - dy_cap * dy_cap), 1)  # 73.3

    # Upper arch ring from k=13 -> 14 -> 15 -> 0 -> 1 -> 2 -> 3, then back along inner circle r=82!
    up_ring = [f"M{pts_outer[13][0]:.1f},{pts_outer[13][1]:.1f}"]
    for k in (14, 0, 2):
        pk, nv = pts_outer[k], pts_outer[(k + 1) % 16]
        up_ring.append(f"Q{pk[0]:.1f},{pk[1]:.1f} {nv[0]:.1f},{nv[1]:.1f}")
    up_ring.append(f"H{cx + dx_in:.1f}")
    up_ring.append(f"A{r_in:.1f},{r_in:.1f} 0 0 0 {cx - dx_in:.1f},{pts_outer[13][1]:.1f}")
    up_ring.append("Z")

    # Lower arch ring from k=5 -> 6 -> 7 -> 8 -> 9 -> 10 -> 11, then back along inner circle r=82!
    lo_ring = [f"M{pts_outer[5][0]:.1f},{pts_outer[5][1]:.1f}"]
    for k in (6, 8, 10):
        pk, nv = pts_outer[k], pts_outer[(k + 1) % 16]
        lo_ring.append(f"Q{pk[0]:.1f},{pk[1]:.1f} {nv[0]:.1f},{nv[1]:.1f}")
    lo_ring.append(f"H{cx - dx_in:.1f}")
    lo_ring.append(f"A{r_in:.1f},{r_in:.1f} 0 0 0 {cx + dx_in:.1f},{pts_outer[5][1]:.1f}")
    lo_ring.append("Z")

    # Upper rising sun-arch (y=58..88) + Lower grounded vessel bowl (y=168..198)
    sun = "M128,88 A32,32 0 0 1 192,88 Z"
    bowl = "M122,168 H198 C192,188 178,198 160,198 C142,198 128,188 122,168 Z"

    # Horizontal ribbon banner (x=14..306, y=102..154, exact 60 deg swallowtail notches!)
    dx60 = round(26.0 / math.tan(math.radians(60)), 1)  # 15.0
    banner = f"M14,102 H306 L{306 - dx60:g},128 L306,154 H14 L{14 + dx60:g},128 Z"

    d_word, w_word, h_word = typeface.render_word("condensed", 0, 0, scale=0.33, tracking=11.0)
    wx = round(cx - w_word / 2, 1)
    wy = round(cy - h_word / 2, 1)
    d_word, _, _ = typeface.render_word("condensed", wx, wy, scale=0.33, tracking=11.0)

    seal_d = " ".join(up_ring) + " " + " ".join(lo_ring) + " " + sun + " " + bowl
    body = (
        f'  <g id="emblem">\n'
        f'    <path fill="{INK}" d="{seal_d}"/>\n'
        f'    <path fill="{INK}" fill-rule="evenodd" d="{banner} {d_word}"/>\n'
        f'  </g>'
    )
    return wrap_svg(W, H, "Triyaans heritage brass seal", body)


# ---------------------------------------------------------------------------
# Concept 6: Mascot / Abstract Character Mark — "Tiffin Pal"
# ---------------------------------------------------------------------------
def concept_06_symbol():
    # Shifted down +4u for vertical optical centring (margins T24 B24)
    # Top brass tiffin handle loop (x=104..152, y=24..50)
    handle = (
        "M102,50 V42 C102,30 112,24 128,24 C144,24 154,30 154,42 V50 H140 V42 "
        "C140,37 135,35 128,35 C121,35 116,37 116,42 V50 Z"
    )
    # Domed tiffin lid (x=64..192, y=50..90)
    lid = "M64,90 C64,62 92,50 128,50 C164,50 192,62 192,90 Z"
    # Straight 90 deg vertical tiffin side latch clasps with rounded grip ends
    left_latch = (
        "M41,84 C47,84 49,88 49,95 V165 C49,172 44,178 37,178 "
        "C30,178 29,172 33,165 V95 C33,88 35,84 41,84 Z"
    )
    right_latch = (
        "M215,84 C209,84 207,88 207,95 V165 C207,172 212,178 219,178 "
        "C226,178 227,172 223,165 V95 C223,88 221,84 215,84 Z"
    )
    # Friendly rounded tiffin container with subtle mid-tier notch grooves (y=172..182)
    t_body = (
        "M78,102 H178 C190,102 198,110 198,122 V166 C192,168 192,176 198,178 V186 "
        "C198,214 176,232 148,232 H108 C80,232 58,214 58,186 V178 C64,176 64,168 58,166 "
        "V122 C58,110 66,102 78,102 Z"
    )
    # Joyful curved hospitality smile-eyes (thick 11u arches!) + warm wide happy grin
    eye_l = (
        "M80,146 C80,130 92,124 100,124 C108,124 118,130 118,146 "
        "C118,151 111,152 108,147 C106,140 103,137 100,137 C97,137 94,140 92,147 "
        "C89,152 80,151 80,146 Z"
    )
    eye_r = (
        "M138,146 C138,130 148,124 156,124 C164,124 176,130 176,146 "
        "C176,151 167,152 164,147 C162,140 159,137 156,137 C153,137 150,140 148,147 "
        "C145,152 138,151 138,146 Z"
    )
    smile = "M96,168 H160 C160,192 146,204 128,204 C110,204 96,192 96,168 Z"

    all_d = f"{handle} {lid} {left_latch} {right_latch} {t_body} {eye_l} {eye_r} {smile}"
    return f'    <path fill="{INK}" fill-rule="evenodd" d="{all_d}"/>'


# ---------------------------------------------------------------------------
# Concept 7: Abstract Geometric / Architectural Motif — "Mandapa Hearth"
# ---------------------------------------------------------------------------
def concept_07_symbol():
    # Unified Stepped South Indian Mandapa Pavilion (zero cactus risk!) over communal Thali crescent!
    # Outer pavilion silhouette: stepped temple-cornice roofline (side wings y=76..152, center crown y=32..152)
    # with 3 crisp arched doorways carved inside via fill-rule="evenodd"!
    pavilion_outer = (
        "M42,152 V92 C42,80 50,74 62,74 H88 V58 C88,40 104,28 128,28 "
        "C152,28 168,40 168,58 V74 H194 C206,74 214,80 214,92 V152 Z"
    )
    # 3 arched mandapa portal cutouts (generous >=20u widths, clear walls >=14u!)
    door_c = "M114,152 V96 A14,14 0 0 1 142,96 V152 Z"
    door_l = "M62,152 V112 A11,11 0 0 1 84,112 V152 Z"
    door_r = "M172,152 V112 A11,11 0 0 1 194,112 V152 Z"

    # Grounded semicircular communal thali crescent (y=166..230, x=36..220)
    thali = "M36,166 Q128,186 220,166 A96,96 0 0 1 36,166 Z"
    return (
        f'    <path fill="{INK}" fill-rule="evenodd" d="{pavilion_outer} {door_l} {door_c} {door_r}"/>\n'
        f'    <path fill="{INK}" d="{thali}"/>'
    )


# ---------------------------------------------------------------------------
# Concept 8: Dynamic / Modular Chain System — "Thali Bento Grid"
# ---------------------------------------------------------------------------
def concept_08_symbol():
    # Arched-top kudu frame + structural T partition + 3 rounded modular culinary primitives
    outer = (
        "M24,62 C24,38 72,22 128,22 C184,22 232,38 232,62 "
        "V200 A32,32 0 0 1 200,232 H56 A32,32 0 0 1 24,200 Z"
    )
    cell_top = "M44,64 C44,50 82,42 128,42 C174,42 212,50 212,64 V112 H44 Z"
    cell_bl = "M44,132 H118 V212 H60 A16,16 0 0 1 44,196 Z"
    cell_br = "M138,132 H212 V196 A16,16 0 0 1 196,212 H138 Z"
    frame_d = f"{outer} {cell_top} {cell_bl} {cell_br}"

    # Top cell: optically centered rising hearth sun-dome (y=59..95 inside y=42..112)
    icon_top = "M92,95 A36,36 0 0 1 164,95 Z"
    # Bottom-left cell: 45-deg bold cardamom spice leaf (centered in [44..118] x [132..212])
    icon_bl = "M59,195 C59,169 73,153 103,150 C100,180 84,195 59,195 Z"
    # Bottom-right cell: rounded folded dosa cone / triangle (r=6 corners sharing DNA with outer frame!)
    icon_br = (
        "M153,188 V158 C153,152 158,150 163,155 L193,185 C198,190 196,195 190,195 "
        "H160 C155,195 153,192 153,188 Z"
    )

    return (
        f'    <path fill="{INK}" fill-rule="evenodd" d="{frame_d}"/>\n'
        f'    <path fill="{INK}" d="{icon_top} {icon_bl} {icon_br}"/>'
    )


def main():
    base = "/Users/pidev/orca/workspaces/Logo_Design/create-logos-agent-1/triyaans-identity"
    cdir = os.path.join(base, "concepts")
    idir = os.path.join(base, "iterations")
    os.makedirs(cdir, exist_ok=True)
    os.makedirs(idir, exist_ok=True)

    specs = [
        ("01-uruli-triad", concept_01_symbol(), "upper", "Triyaans — Uruli Triad", 0.78, 34, 0.80, 12.0),
        ("02-leaf-cut-t", concept_02_symbol(), "humanist", "Triyaans — Spice-Cut T", 0.78, 34, 0.84, 9.0),
        ("03-tr-monogram", concept_03_symbol(), "upper", "Triyaans — TR Vessel Monogram", 0.78, 36, 0.80, 12.0),
        ("06-tiffin-pal", concept_06_symbol(), "rounded", "Triyaans — Tiffin Pal", 0.78, 32, 0.84, 9.0),
        ("07-mandapa-hearth", concept_07_symbol(), "architectural", "Triyaans — Mandapa Hearth", 0.78, 34, 0.76, 20.0),
        ("08-thali-grid", concept_08_symbol(), "humanist", "Triyaans — Thali Bento Grid", 0.76, 34, 0.84, 9.0),
    ]

    for slug, sym_body, wmode, title, s_sc, gap, w_sc, tr in specs:
        sym_svg = wrap_svg(256, 256, f"{title} symbol", f'  <g id="symbol">\n{sym_body}\n  </g>')
        lock_svg = make_lockup(sym_body, wmode, f"{title} lockup", s_sc, gap, w_sc, tr)
        for folder, suf in ((idir, "-v3"), (cdir, "")):
            with open(os.path.join(folder, f"agy-{slug}-symbol{suf}.svg"), "w") as fh:
                fh.write(sym_svg)
            with open(os.path.join(folder, f"agy-{slug}-lockup{suf}.svg"), "w") as fh:
                fh.write(lock_svg)

    wm_svg = concept_04_wordmark()
    wm_icon_svg = wrap_svg(256, 256, "Triyaans bespoke wordmark icon", f'  <g id="symbol">\n{concept_04_icon()}\n  </g>')
    for folder, suf in ((idir, "-v3"), (cdir, "")):
        with open(os.path.join(folder, f"agy-04-triyaans-wordmark{suf}.svg"), "w") as fh:
            fh.write(wm_svg)
        with open(os.path.join(folder, f"agy-04-triyaans-wordmark-icon{suf}.svg"), "w") as fh:
            fh.write(wm_icon_svg)

    seal_sym = wrap_svg(256, 256, "Triyaans Ashta seal small symbol", f'  <g id="symbol">\n{concept_05_symbol()}\n  </g>')
    seal_lock = concept_05_lockup()
    for folder, suf in ((idir, "-v3"), (cdir, "")):
        with open(os.path.join(folder, f"agy-05-ashta-seal-symbol{suf}.svg"), "w") as fh:
            fh.write(seal_sym)
        with open(os.path.join(folder, f"agy-05-ashta-seal-lockup{suf}.svg"), "w") as fh:
            fh.write(seal_lock)

    print("Generated all 16 v3 concept SVGs.")


if __name__ == "__main__":
    main()
