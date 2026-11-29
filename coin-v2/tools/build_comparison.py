#!/usr/bin/env python3
"""Generate a Claude-Design-inspired Before & After + Macro Detail Comparison Board."""
import html
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_SVG = os.path.join(ROOT, "source", "3d-04-brass-enamel-coin.svg")
V2_A_SVG = os.path.join(ROOT, "iterations", "v2-a-heritage-emerald.svg")
V2_B_SVG = os.path.join(ROOT, "iterations", "v2-b-claude-terracotta-inlay.svg")
V2_C_SVG = os.path.join(ROOT, "iterations", "v2-c-sovereign-milled.svg")
OUT_SVG = os.path.join(ROOT, "sheets", "before-after-comparison.svg")


def embed_svg(path, key, x, y, w, h, crop_vb=None):
    raw = open(path, encoding="utf-8").read()
    raw = re.sub(r"<\?xml[^>]*\?>|<!DOCTYPE[^>]*>", "", raw, flags=re.I)
    raw = re.sub(r'\bid="([^"]+)"', lambda m: f'id="{key}-{m.group(1)}"', raw)
    raw = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{key}-{m.group(1)})", raw)
    raw = re.sub(r'(xlink:href|href)="#([^"]+)"', lambda m: f'{m.group(1)}="#{key}-{m.group(2)}"', raw)
    m = re.search(r"<svg\b[^>]*>", raw)
    tag = m.group(0)
    if crop_vb is None:
        m_vb = re.search(r'viewBox="([^"]+)"', tag)
        vb_str = m_vb.group(1) if m_vb else "0 0 1024 1024"
    else:
        vb_str = f"{crop_vb[0]} {crop_vb[1]} {crop_vb[2]} {crop_vb[3]}"
    new_tag = re.sub(r'\s(width|height|x|y|viewBox|preserveAspectRatio|overflow)\s*=\s*"[^"]*"', "", tag)
    new_tag = (
        new_tag[:-1].rstrip("/")
        + f' viewBox="{vb_str}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" overflow="hidden" preserveAspectRatio="xMidYMid slice">'
    )
    return raw.replace(tag, new_tag, 1)


def main():
    W, H = 1920, 1460
    bg = "#F5F4ED"
    card = "#FAF9F5"
    border = "#DDD9CC"
    ink = "#141413"
    muted = "#6E6A61"
    terracotta = "#C96442"
    sans = 'font-family="system-ui,-apple-system,Helvetica,Arial,sans-serif"'
    serif = 'font-family="Georgia,Charter,Times,serif"'

    # Define clip paths for each zoom viewport so nothing spills in rsvg-convert!
    # Zoom box layout: each card width=424, padding=20 -> two stacked or side-by-side windows
    # Side-by-side square/tall boxes? Actually STACKED (top BEFORE, bottom AFTER) gives WIDE landscape crops (380x132)!
    # Think about how much better WIDE crops are for curved typography (`TRIYAAN'S`, `FOOD COURT`) and central bowl!
    cw, gap = 424, 32
    zw, zh = 424, 510
    zy = 820
    zy_cards = zy + 54

    defs_clips = []
    zoom_specs = [
        # (title, vb_src, vb_v2, note) -> landscape box 380 x 146 (ratio ~ 2.6:1)
        ("1. Editorial Chiseled Typography", (95, 58, 330, 126), (190, 128, 644, 246),
         "Flared wedge serifs, crisp curled ’ & 3D bevel catch-light."),
        ("2. Sculpted Uruli, Dome & Leaves", (146, 174, 234, 158), (294, 316, 436, 360),
         "Turned rolled rim, lathe belly bounce, finial knop & midrib leaves."),
        ("3. Multi-Tier Bezel & Terracotta Ring", (24, 176, 178, 156), (44, 380, 326, 250),
         "Extruded rim wall, CNC groove, opposing inner bevel & faceted studs."),
        ("4. Bottom Legend & Basin Contrast", (95, 340, 330, 134), (190, 650, 644, 260),
         "Warm gold lower bounce keeps COURT crisp against deep enamel."),
    ]
    # Note: for box 2 (Uruli, Dome, Leaves), aspect 436x360 is 1.21:1, so let's make all zoom boxes clean 380x154 or use square-ish for #2/#3?
    # Actually, making all 4 zoom panes 380x156 (with matched aspect viewBoxes so slice/meet doesn't clip anything unintended!) is super clean!
    # Recompute exact 380:156 (= 2.436:1) or 380:160 (= 2.375:1) viewBoxes for #1,#4 and 180x220 for #2,#3? No, consistent stacked 380x156 with matched viewBoxes!
    # Let's check #2 Uruli+Leaves: height is y=316..676 (360u). Width 360 * 2.375 = 855u! That shows the whole inner medallion horizontally + uruli at huge 200% zoom!
    zoom_specs = [
        ("1. Editorial Chiseled Typography", (85, 62, 350, 144), (170, 128, 684, 282),
         "Flared wedge serifs, bold curled ’ & 3D bevel catch-light."),
        ("2. Sculpted Uruli, Dome & Leaves", (82, 174, 358, 154), (154, 316, 716, 362),
         "Turned rolled rim, lathe belly bounce, finial knop & midrib leaves."),
        ("3. Multi-Tier Bezel & Terracotta Ring", (18, 186, 210, 128), (36, 412, 410, 210),
         "Extruded rim wall, CNC groove, opposing inner bevel & faceted studs."),
        ("4. Bottom Legend & Basin Contrast", (72, 316, 376, 166), (144, 608, 736, 326),
         "Warm gold lower bounce keeps COURT crisp against deep enamel."),
    ]

    for i in range(4):
        zx = 64 + i * (zw + gap)
        defs_clips.append(f'<clipPath id="clip_b_{i}"><rect x="{zx + 22}" y="{zy_cards + 52}" width="380" height="156" rx="10"/></clipPath>')
        defs_clips.append(f'<clipPath id="clip_a_{i}"><rect x="{zx + 22}" y="{zy_cards + 226}" width="380" height="156" rx="10"/></clipPath>')

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
        f'<defs>{"".join(defs_clips)}</defs>',
        f'<rect width="{W}" height="{H}" fill="{bg}"/>',
        f'<rect x="64" y="50" width="136" height="28" rx="14" fill="{terracotta}" fill-opacity="0.14"/>',
        f'<text x="132" y="69" {sans} font-size="12" font-weight="700" fill="{terracotta}" text-anchor="middle" letter-spacing="1.4">DESIGN ITERATION</text>',
        f'<text x="64" y="128" {serif} font-size="44" font-weight="700" fill="{ink}">Triyaan’s Food Court — Medallion Evolution</text>',
        f'<text x="64" y="164" {sans} font-size="19" fill="{muted}">From 520px flat sticker-shadow proof (left) to 4K multi-tier sculpted relief inspired by Claude Design’s editorial warmth and tactile precision.</text>',
        f'<line x1="64" y1="192" x2="{W - 64}" y2="192" stroke="{border}" stroke-width="1.5"/>',
    ]

    cards = [
        ("SOURCE · 520px", "3d-04-brass-enamel-coin", SRC_SVG, "Flat sans, tiny apostrophe, offset opacity shadows, plain D-bowl & lid.", False),
        ("v2-A · 4K VECTOR", "Heritage Emerald & Brass", V2_A_SVG, "Machined double bezel, chiseled serif relief, turned uruli & midrib leaves.", False),
        ("v2-B · RECOMMENDED", "Claude Terracotta Cloisonné", V2_B_SVG, "Terracotta kiln-enamel inlay ring, champagne brass & warm literary restraint.", True),
        ("v2-C · 4K VECTOR", "Sovereign Milled Medallion", V2_C_SVG, "Reeded sovereign coin perimeter, stepped watch collar & 4 cardinal pips.", False),
    ]
    ch = 562
    x0, y0 = 64, 220
    for i, (badge, title, path, desc, rec) in enumerate(cards):
        cx = x0 + i * (cw + gap)
        stroke = terracotta if rec else border
        sw = 2.5 if rec else 1.2
        parts.append(f'<rect x="{cx}" y="{y0}" width="{cw}" height="{ch}" rx="20" fill="{card}" stroke="{stroke}" stroke-width="{sw}"/>')
        badge_bg = terracotta if rec else "#E8E5DA"
        badge_fg = "#FAF9F5" if rec else "#4B4842"
        parts.append(f'<rect x="{cx + 26}" y="{y0 + 24}" width="168" height="26" rx="13" fill="{badge_bg}"/>')
        parts.append(f'<text x="{cx + 110}" y="{y0 + 41}" {sans} font-size="11.5" font-weight="700" fill="{badge_fg}" text-anchor="middle" letter-spacing="1.1">{html.escape(badge)}</text>')
        parts.append(embed_svg(path, f"top{i}", cx + 32, y0 + 66, cw - 64, 356))
        parts.append(f'<text x="{cx + 26}" y="{y0 + 456}" {serif} font-size="22" font-weight="700" fill="{ink}">{html.escape(title)}</text>')
        words, lines, line = desc.split(), [], ""
        for w in words:
            if len(line) + len(w) + 1 > 44 and line:
                lines.append(line); line = ""
            line += (" " if line else "") + w
        if line:
            lines.append(line)
        for li, ln in enumerate(lines[:3]):
            parts.append(f'<text x="{cx + 26}" y="{y0 + 486 + li * 22}" {sans} font-size="15" fill="{muted}">{html.escape(ln)}</text>')

    parts.append(f'<text x="64" y="{zy}" {serif} font-size="28" font-weight="700" fill="{ink}">Part-by-Part Macro Craft Comparison</text>')
    parts.append(f'<text x="64" y="{zy + 28}" {sans} font-size="16" fill="{muted}">Every element rebuilt with consistent 315° studio key light, solid cast shadows, extruded bevel walls, and zero filter blur.</text>')

    for i, (ztitle, vb_src, vb_v2, znote) in enumerate(zoom_specs):
        zx = 64 + i * (zw + gap)
        parts.append(f'<rect x="{zx}" y="{zy_cards}" width="{zw}" height="{zh}" rx="18" fill="{card}" stroke="{border}" stroke-width="1.2"/>')
        parts.append(f'<text x="{zx + 22}" y="{zy_cards + 34}" {sans} font-size="16" font-weight="700" fill="{ink}">{html.escape(ztitle)}</text>')

        # Top window: BEFORE (clipped strictly)
        parts.append(f'<rect x="{zx + 22}" y="{zy_cards + 52}" width="380" height="156" rx="10" fill="#FFFFFF" stroke="{border}" stroke-width="1"/>')
        parts.append(f'<g clip-path="url(#clip_b_{i})">' + embed_svg(SRC_SVG, f"zsrc{i}", zx + 22, zy_cards + 52, 380, 156, crop_vb=vb_src) + '</g>')
        parts.append(f'<rect x="{zx + 32}" y="{zy_cards + 62}" width="72" height="22" rx="6" fill="#141413" fill-opacity="0.78"/>')
        parts.append(f'<text x="{zx + 68}" y="{zy_cards + 77}" {sans} font-size="10.5" font-weight="700" fill="#FAF9F5" text-anchor="middle" letter-spacing="1">BEFORE</text>')

        # Bottom window: AFTER v2-B (clipped strictly)
        parts.append(f'<rect x="{zx + 22}" y="{zy_cards + 226}" width="380" height="156" rx="10" fill="#FFFFFF" stroke="{terracotta}" stroke-width="1.5"/>')
        parts.append(f'<g clip-path="url(#clip_a_{i})">' + embed_svg(V2_B_SVG, f"zv2{i}", zx + 22, zy_cards + 226, 380, 156, crop_vb=vb_v2) + '</g>')
        parts.append(f'<rect x="{zx + 32}" y="{zy_cards + 236}" width="96" height="22" rx="6" fill="{terracotta}"/>')
        parts.append(f'<text x="{zx + 80}" y="{zy_cards + 251}" {sans} font-size="10.5" font-weight="700" fill="#FAF9F5" text-anchor="middle" letter-spacing="1">AFTER (v2-B)</text>')

        words, lines, line = znote.split(), [], ""
        for w in words:
            if len(line) + len(w) + 1 > 44 and line:
                lines.append(line); line = ""
            line += (" " if line else "") + w
        if line:
            lines.append(line)
        for li, ln in enumerate(lines[:2]):
            parts.append(f'<text x="{zx + 22}" y="{zy_cards + 414 + li * 21}" {sans} font-size="14.5" fill="{muted}">{html.escape(ln)}</text>')
        parts.append(f'<text x="{zx + 22}" y="{zy_cards + 480}" {sans} font-size="12.5" fill="{terracotta}" font-weight="600">Vector pure-path · Zero filter blur · 4K PNG ready</text>')

    parts.append("</svg>")
    os.makedirs(os.path.dirname(OUT_SVG), exist_ok=True)
    with open(OUT_SVG, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print("Wrote", OUT_SVG)


if __name__ == "__main__":
    main()
