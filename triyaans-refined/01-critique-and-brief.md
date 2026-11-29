# Triyaans — Round 2 Critique, Equity Audit & Design Brief

## 1. Honest Diagnosis of Existing Project Concepts
Reviewing all logos created in Round 1 across `triyaans/`, `triyaans-identity/` (`agy-*`), and `triyaans-logo-system/` (`copilot-*`) against `logo-design` craft criteria and the tactile quality bar set by `3d-04-brass-enamel-coin.png`:

### Why Round 1 Felt Too Minimalistic or Slop-Like
| Folder / Concept | Assessment | Verdict |
|---|---|---|
| `triyaans/wordmark-v1..v22` | Plain black geometric sans wordmark with zero symbol or dimensionality. | **Cut** (too minimalistic) |
| `agy-01-uruli-triad` | Strongest culinary silhouette: turned-rim South Indian *uruli* + 3 spice-flame petals. Flat 1-bit black fill felt stark on its own, though the exact motif shines when given brass/enamel materiality in `3d-04-brass-enamel-coin.png`. | **Promote & Elevate → Direction A** |
| `agy-02-leaf-cut-t` | Chunky rounded `T` with a teardrop hole. Reads like a generic tech/SaaS monogram. | **Cut** (too simplistic) |
| `agy-03-tr-monogram` | Clean geometric `TR` letters, but cold and corporate with little culinary hospitality. | **Cut** (too corporate/minimal) |
| `agy-04-triyaans-wordmark` | Plain wordmark + `Ti` icon; carries no depth or heritage presence. | **Cut** (too minimalistic) |
| `agy-05-ashta-seal` | Good 8-fold Chettinad seal impulse, weakened by a flat black ribbon slapped over two half-circles and an over-reduced `T`-over-bowl small icon. | **Merge into Direction A** (elevated coin/seal relief) |
| `agy-06-tiffin-pal` | Cartoon smiling face inside a tiffin pot; reads like AI mascot slop. | **Cut** (slop-like) |
| `agy-07-mandapa-hearth` | Culturally ownable South Indian stepped *mandapa* arches over a shared platter, currently drawn as flat black silhouettes that need architectural depth planes. | **Promote & Elevate → Direction C** |
| `agy-08-thali-grid` | Boxy wireframe grid resembling a UI dashboard icon rather than warm hospitality. | **Cut** (generic tech UI slop) |
| `copilot-a-tiffin` | Stacked pill bars read like batteries or burger patties at small size. | **Cut** (too blocky/plain) |
| `copilot-b-tumbler` | Uniquely South Indian concept: filter-coffee *davara* & *tumbler* carving a negative-space `T`. Currently reduced to a flat black circle + white rectangle and bar. | **Promote & Elevate → Direction B** |
| `copilot-c-curry-t` | Three plain ovals arranged as a `T`; reads like a quick wireframe placeholder. | **Cut** (too simplistic) |
| `copilot-d-wordmark` | Rounded sans `triyaans` with a plain underline. | **Cut** (too minimalistic) |
| `copilot-e-seal` | Sawtooth bottle-cap border around three ovals and raw text; rough execution of a heritage coin seal. | **Superseded by Direction A** |
| `copilot-f-idli` | Smiling dome with a single squiggle line above; reads like cartoon emoji slop. | **Cut** (slop-like) |
| `copilot-g-gopuram` | 15 stacked semicircles in a triangle; mechanical repetition with no focal craft. | **Cut** (simplistic grid slop) |
| `copilot-h-tile` | Rounded square with a single leaf cutout; indistinguishable from generic eco/fintech apps. | **Cut** (generic SaaS minimal) |

---

## 2. Craft Study: What Makes `3d-04-brass-enamel-coin.png` Work — and How We Push Further
**What works in `3d-04-brass-enamel-coin.png`:**
- **Cohesive physical materiality**: Instead of floating Web-2.0 shiny spheres or blurry `<filter>` drop shadows, every highlight, chamfer gradient, and crisp offset relief shadow models a **minted brushed-brass & kiln-fired deep emerald enamel medallion**.
- **Opposing bevel logic**: An outer top-left lit metallic rim paired with an oppositely lit inner bevel ridge creates genuine machined 3D depth in clean vector gradients.
- **Disciplined palette**: Rich gold/brass tones anchored against a deep dark emerald enamel field (`#196342` → `#061F14`) so raised motifs pop cleanly.

**Refinements applied in `triyaans-refined/`:**
1. **No drop-shadow sticker halo or off-center canvas**: Centered cleanly on `256×256` with solid dark enamel relief colors (no `fill-opacity` haze, no `<filter>`, no tiny speck details `< 1/48` canvas).
2. **Sculpted central iconography**: Replace flat D-shapes and plain oval petals with turned-rim *uruli* bevel recesses and faceted goldsmith flame petals, plus true architectural/sculptural craft across all three directions.
3. **Bespoke typography & companion lockups**: Custom-constructed vector letterforms (`TRIYAANS` / `SOUTH INDIAN`, zero `<text>`) paired with horizontal lockups for storefront signage, menus, and headers.
4. **Dual-master discipline (`logo-design` skill)**: Every concept ships both its **flagship dimensional mark** (`*-symbol.svg` + `*-lockup.svg`) AND a **pure 1-color flat master** (`*-flat.svg`) verified at 16–32 px and against `svg_audit.py`.

---

## 3. Round 2 Brief & Three Iterated Directions
- **Brand**: **Triyaans** (South Indian Casual Dining; uppercase `TRIYAANS` / title-case `Triyaans`).
- **Adjectives**: Authentic · Tactile · Heritage-Crafted · Warm · Appetizing · Dimensional.
- **Off-Limits**: Flat 1-bit SaaS stick-icons, smiling food mascots, blurry filters, neon rainbow gradients, cheesy Web-2.0 glossy spheres, generic curry-pot clipart.

| # | Concept Name | Iterated From | Material & Depth Language | Mark Type |
|---|---|---|---|---|
| **A** | **Emerald & Brass Uruli Medallion** | `3d-04-brass-enamel-coin` + `agy-01-uruli-triad` + `agy-05-ashta-seal` | Brushed champagne-to-burnished brass double bezel, recessed radial emerald enamel, scalloped Chettinad inner ring, faceted triad flames & turned-rim *uruli*. | Heritage Enamel Seal Emblem |
| **B** | **Copper & Espresso Davara T** | `copilot-b-tumbler` | Spun copper-bronze lathe bezel, roasted espresso concave well, raised ivory-crema & brass *tumbler-T* cradled in a sculpted *davara* saucer. | Dimensional Negative-Space Monogram |
| **C** | **Terracotta & Gold Mandapa Crest** | `agy-07-mandapa-hearth` | Stepped Chettinad *mandapa* plaque with beveled sandstone-gold frame, deep terracotta colonnade shadows, glowing saffron hearth arches & brass *thali* threshold. | Layered Architectural Crest |
