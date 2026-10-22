"""Procedural generator replicating the 3 reference backgrounds uploaded by the user:
1. Celadon Cracked Stone (Pale ice-blue/cyan chipped stone with 3D bevels and dark cleavage lines)
   -> design/assets/bg-celadon-cracked-stone.svg
2. Black Portoro Marble with Intricate Gold Network (Deep obsidian with sprawling kintsugi veins and craquelure)
   -> design/assets/bg-black-portoro-gold.svg
3. White Carrara Marble with Gold Leaf & Smoky Quartz (Luminous Carrara with gold leaf fissures and mineral hairlines)
   -> design/assets/bg-white-carrara-gold.svg
"""
import math
import random
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design")
ASSETS_DIR = ROOT / "assets"
PREVIEWS_DIR = ROOT / "previews"
PENPOT_ASSETS = ROOT / "penpot-assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
PENPOT_ASSETS.mkdir(parents=True, exist_ok=True)


def create_fracture_path(start, end, control_points, depth=4, roughness=0.18, seed=42):
    rng = random.Random(seed)
    points = [start] + control_points + [end]

    for d in range(depth):
        new_pts = [points[0]]
        cur_rough = roughness / (1.26 ** d)
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length, dx / length

            disp = rng.uniform(-1.0, 1.0) * cur_rough * length
            tang = rng.uniform(-0.08, 0.08) * length

            mid_x = (x1 + x2) / 2 + nx * disp + (dx / length) * tang
            mid_y = (y1 + y2) / 2 + ny * disp + (dy / length) * tang

            new_pts.append((mid_x, mid_y))
            new_pts.append((x2, y2))
        points = new_pts
    return points


def points_to_d(pts):
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def points_at(pts, idx):
    idx = max(0, min(len(pts) - 1, idx))
    return pts[idx]


def generate_ribbon_polygon(pts, width_fn, offset_fn=None, seed=99):
    rng = random.Random(seed)
    left_pts, right_pts = [], []
    n = len(pts)

    for i, (x, y) in enumerate(pts):
        px, py = points_at(pts, i - 1)
        qx, qy = points_at(pts, i + 1)
        dx, dy = qx - px, qy - py
        length = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / length, dx / length

        t = i / max(n - 1, 1)
        base_w = width_fn(t, rng)
        off = offset_fn(t, rng) if offset_fn else 0.0

        cx = x + nx * off
        cy = y + ny * off

        left_pts.append((cx + nx * (base_w / 2), cy + ny * (base_w / 2)))
        right_pts.append((cx - nx * (base_w / 2), cy - ny * (base_w / 2)))

    poly = left_pts + right_pts[::-1]
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"


def generate_craquelure_threads(source_pts, count, max_length, spread_dir, w_bounds, h_bounds, seed=777):
    rng = random.Random(seed)
    lines = []
    n = len(source_pts)

    for _ in range(count):
        idx = rng.randint(2, n - 3)
        sx, sy = source_pts[idx]

        base_angle = rng.uniform(0, 2 * math.pi) if spread_dir == 0 else (math.pi if spread_dir < 0 else 0.0)
        angle = base_angle + rng.uniform(-0.85, 0.85)
        cur_len = rng.uniform(25, max_length)

        cur_x, cur_y = sx, sy
        path = [(cur_x, cur_y)]
        steps = rng.randint(3, 7)
        step_len = cur_len / steps

        for _ in range(steps):
            angle += rng.uniform(-0.45, 0.45)
            cur_x += math.cos(angle) * step_len
            cur_y += math.sin(angle) * step_len
            if 0 <= cur_x <= w_bounds and 0 <= cur_y <= h_bounds:
                path.append((cur_x, cur_y))

        if len(path) > 1:
            lines.append(path)
    return lines


# ==============================================================================
# 1. BUILDER: CELADON CRACKED STONE (Pale ice-blue/cyan with 3D chiseled facets)
# ==============================================================================
def build_celadon_cracked_stone(w=1440, h=900):
    """Replicates ref-cracked-celadon-stone.png with polygonal plates, bevel shading, and dark cleavage."""
    junc1 = (int(w * 0.46), int(h * 0.48))
    junc2 = (int(w * 0.74), int(h * 0.30))
    junc3 = (int(w * 0.26), int(h * 0.70))
    junc4 = (int(w * 0.86), int(h * 0.65))

    # Master cleavage paths
    f1 = create_fracture_path((int(w * 0.22), -30), junc1, [(int(w * 0.32), int(h * 0.18))], depth=4, roughness=0.18, seed=11)
    f2 = create_fracture_path(junc1, junc2, [(int(w * 0.58), int(h * 0.36))], depth=3, roughness=0.16, seed=22)
    f3 = create_fracture_path(junc2, (int(w * 0.76), -30), [(int(w * 0.74), int(h * 0.10))], depth=3, roughness=0.18, seed=33)
    f4 = create_fracture_path(junc2, (w + 30, int(h * 0.32)), [(int(w * 0.88), int(h * 0.28))], depth=3, roughness=0.16, seed=44)
    f5 = create_fracture_path(junc1, junc3, [(int(w * 0.35), int(h * 0.58))], depth=4, roughness=0.18, seed=55)
    f6 = create_fracture_path(junc3, (int(w * 0.30), h + 30), [(int(w * 0.28), int(h * 0.86))], depth=3, roughness=0.16, seed=66)
    f7 = create_fracture_path(junc3, (-30, int(h * 0.66)), [(int(w * 0.10), int(h * 0.68))], depth=3, roughness=0.17, seed=77)
    f8 = create_fracture_path(junc1, (int(w * 0.54), h + 30), [(int(w * 0.50), int(h * 0.74))], depth=4, roughness=0.18, seed=88)
    f9 = create_fracture_path(junc2, junc4, [(int(w * 0.80), int(h * 0.48))], depth=3, roughness=0.17, seed=99)
    f10 = create_fracture_path(junc4, (w + 30, int(h * 0.80)), [(int(w * 0.94), int(h * 0.72))], depth=3, roughness=0.16, seed=101)
    f11 = create_fracture_path(junc4, (int(w * 0.80), h + 30), [(int(w * 0.82), int(h * 0.86))], depth=3, roughness=0.16, seed=111)
    f12 = create_fracture_path((-30, int(h * 0.26)), (int(w * 0.26), int(h * 0.24)), [(int(w * 0.10), int(h * 0.22))], depth=3, roughness=0.17, seed=121)

    all_fractures = [f1, f2, f3, f4, f5, f6, f7, f8, f9, f10, f11, f12]

    # Individual polygonal stone plate paths for realistic 3D bevel pillowing
    plate_center = f1[::-1] + f2 + f9 + f10 + [(w + 30, h + 30), (-30, h + 30)]  # approximate bounding
    # We can use radial shading highlights placed across key plates
    plate_lights = [
        (int(w * 0.34), int(h * 0.36), 260),
        (int(w * 0.64), int(h * 0.22), 220),
        (int(w * 0.16), int(h * 0.50), 200),
        (int(w * 0.44), int(h * 0.76), 240),
        (int(w * 0.72), int(h * 0.68), 240),
        (int(w * 0.88), int(h * 0.22), 180),
    ]

    hairlines = []
    rng = random.Random(777)
    for f in all_fractures[:8]:
        sub = generate_craquelure_threads(f, count=5, max_length=100, spread_dir=0, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        hairlines.extend(sub)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <!-- Organic Celadon Mineral Grain -->
    <filter id="celadonGrain" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.008" numOctaves="4" seed="444" result="noise" />
      <feColorMatrix type="matrix" values="
        0.55 0 0 0 0.58
        0 0.58 0 0 0.64
        0 0 0.62 0 0.70
        0 0 0 0.50 0" in="noise" result="softCloud" />
      <feBlend mode="multiply" in="SourceGraphic" in2="softCloud" />
    </filter>

    <filter id="creviceDeepShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="-3" dy="3.5" stdDeviation="5" flood-color="#111c26" flood-opacity="0.80" />
      <feDropShadow dx="2" dy="-2" stdDeviation="2.5" flood-color="#ffffff" flood-opacity="0.75" />
    </filter>

    <linearGradient id="celadonBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f0f6fb" />
      <stop offset="35%" stop-color="#e0edf7" />
      <stop offset="70%" stop-color="#c9dceb" />
      <stop offset="100%" stop-color="#b5cbdb" />
    </linearGradient>
  </defs>

  <!-- 1. BASE STONE LAYER -->
  <rect width="{w}" height="{h}" fill="url(#celadonBase)" filter="url(#celadonGrain)" />

  <!-- 2. SHADED FACET LIGHTING (Creates individual plate pillowing) -->
  <g opacity="0.45">
    {''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" filter="blur(30px)" />' for cx, cy, r in plate_lights)}
  </g>

  <!-- 3. DEEP BEVELED CAST SHADOW ON FRACTURES -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <!-- Broad ambient shadow -->
    {''.join(f'<path d="{points_to_d(f)}" stroke="#263b4e" stroke-width="11" opacity="0.40" filter="url(#creviceDeepShadow)" />' for f in all_fractures)}
    <!-- Intermediate shadow -->
    {''.join(f'<path d="{points_to_d(f)}" stroke="#192b3a" stroke-width="6" opacity="0.65" />' for f in all_fractures)}
  </g>

  <!-- 4. SUNLIT SPECULAR BEVEL EDGES (Rim light on chipped stone edge) -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.85">
    {''.join(f'<path d="{points_to_d(f)}" stroke="#ffffff" stroke-width="2.2" transform="translate(1.4, -1.4)" />' for f in all_fractures)}
  </g>

  <!-- 5. SHARP INK-BLACK / DEEP CHARCOAL CLEAVAGE FRACTURES -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    {''.join(f'<path d="{points_to_d(f)}" stroke="#0c151c" stroke-width="2.8" />' for f in all_fractures)}
    {''.join(f'<path d="{points_to_d(f)}" stroke="#000000" stroke-width="1.2" />' for f in all_fractures)}
  </g>

  <!-- 6. SECONDARY HAIRLINE CRACKS -->
  <g fill="none" stroke="#223749" stroke-linecap="round" opacity="0.65" stroke-width="0.85">
    {''.join(f'<path d="{points_to_d(h)}" />' for h in hairlines)}
  </g>
</svg>"""
    return svg


# ==============================================================================
# 2. BUILDER: BLACK PORTORO GOLD (Intricate Kintsugi branching network)
# ==============================================================================
def build_black_portoro_gold(w=1440, h=900):
    """Replicates ref-black-portoro-gold.png with obsidian marble, dense sprawling gold ribbons, and craquelure."""
    # Complex multi-arterial network closely replicating the reference
    # Main trunk 1: Upper-left downward diagonal across center
    t1 = create_fracture_path((-20, int(h * 0.12)), (int(w * 0.62), h + 30), [
        (int(w * 0.20), int(h * 0.24)),
        (int(w * 0.34), int(h * 0.44)),
        (int(w * 0.48), int(h * 0.70)),
    ], depth=4, roughness=0.22, seed=101)

    # Main trunk 2: Upper center eastward across upper right
    t2 = create_fracture_path((int(w * 0.45), -30), (w + 30, int(h * 0.42)), [
        (int(w * 0.48), int(h * 0.20)),
        (int(w * 0.68), int(h * 0.26)),
        (int(w * 0.86), int(h * 0.36)),
    ], depth=4, roughness=0.20, seed=202)

    # Cross connector uniting t1 and t2
    b1 = create_fracture_path(t1[int(len(t1) * 0.30)], t2[int(len(t2) * 0.45)], [
        (int(w * 0.40), int(h * 0.28))
    ], depth=3, roughness=0.22, seed=303)

    # Lower branch shooting to bottom right
    b2 = create_fracture_path(t1[int(len(t1) * 0.65)], (w + 30, int(h * 0.82)), [
        (int(w * 0.66), int(h * 0.72)),
        (int(w * 0.84), int(h * 0.76)),
    ], depth=4, roughness=0.19, seed=404)

    # Secondary loop near center
    b3 = create_fracture_path(t1[int(len(t1) * 0.45)], b2[int(len(b2) * 0.35)], [
        (int(w * 0.52), int(h * 0.58))
    ], depth=3, roughness=0.22, seed=505)

    # Branch leftwards into obsidian slab
    b4 = create_fracture_path(t1[int(len(t1) * 0.55)], (-30, int(h * 0.75)), [
        (int(w * 0.16), int(h * 0.62))
    ], depth=3, roughness=0.22, seed=606)

    # Upper left branch
    b5 = create_fracture_path((int(w * 0.14), -30), t1[int(len(t1) * 0.22)], [
        (int(w * 0.08), int(h * 0.10))
    ], depth=3, roughness=0.22, seed=707)

    # Upper right loop
    b6 = create_fracture_path(t2[int(len(t2) * 0.65)], (int(w * 0.86), -30), [
        (int(w * 0.80), int(h * 0.12))
    ], depth=3, roughness=0.20, seed=808)

    all_trunks = [t1, t2, b1, b2, b3, b4, b5, b6]

    # Molten gold ribbons with pooling nodes
    def gold_w(t, rng):
        base = 9.0 + 6.0 * math.sin(t * math.pi * 3.2)
        return max(4.0, base + rng.uniform(-2.5, 4.5))

    def crest_w(t, rng):
        return max(1.8, gold_w(t, rng) * 0.36)

    gold_polys = [generate_ribbon_polygon(tr, gold_w, seed=i * 19) for i, tr in enumerate(all_trunks)]
    crest_polys = [generate_ribbon_polygon(tr, crest_w, offset_fn=lambda t, r: 0.9, seed=i * 31) for i, tr in enumerate(all_trunks)]

    # Rich capillary craquelure web
    capillaries = []
    rng = random.Random(999)
    for tr in all_trunks:
        threads = generate_craquelure_threads(tr, count=22, max_length=150, spread_dir=0, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        capillaries.extend(threads)

    # Sweeping slate-grey quartz strata across black marble
    s1 = create_fracture_path((-30, int(h * 0.35)), (w + 30, int(h * 0.55)), [(int(w * 0.5), int(h * 0.45))], depth=3, roughness=0.10, seed=221)
    s2 = create_fracture_path((-30, int(h * 0.65)), (w + 30, int(h * 0.80)), [(int(w * 0.5), int(h * 0.75))], depth=3, roughness=0.10, seed=222)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <!-- Obsidian Marble Turbulence Filter -->
    <filter id="portoroStoneFilter" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.009" numOctaves="5" seed="555" result="stoneNoise" />
      <feColorMatrix type="matrix" values="
        0.18 0 0 0 0.05
        0 0.20 0 0 0.06
        0 0 0.24 0 0.07
        0 0 0 0.90 0" in="stoneNoise" result="slateCloud" />
      <feBlend mode="screen" in="SourceGraphic" in2="slateCloud" />
    </filter>

    <!-- Granular Gold Leaf Sparkle Filter -->
    <filter id="portoroGoldSparkle" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.18 0.18" numOctaves="3" seed="666" result="granule" />
      <feSpecularLighting in="granule" surfaceScale="2.4" specularConstant="1.6" specularExponent="22" lighting-color="#fff8db" result="specLight">
        <fePointLight x="{w * 0.45}" y="{h * 0.35}" z="180" />
      </feSpecularLighting>
      <feComposite in="specLight" in2="SourceAlpha" operator="in" result="clippedSpec" />
      <feComposite in="SourceGraphic" in2="clippedSpec" operator="arithmetic" k1="0" k2="1.0" k3="0.85" k4="0" />
    </filter>

    <filter id="goldGlowShadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="-2.5" dy="2.5" stdDeviation="4" flood-color="#000000" flood-opacity="0.95" />
    </filter>

    <!-- Gold Gradients -->
    <linearGradient id="pGoldBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6a450c" />
      <stop offset="35%" stop-color="#996a18" />
      <stop offset="70%" stop-color="#bc892a" />
      <stop offset="100%" stop-color="#553406" />
    </linearGradient>

    <linearGradient id="pGoldBody" x1="0%" y1="0%" x2="100%" y2="80%">
      <stop offset="0%" stop-color="#cba23e" />
      <stop offset="25%" stop-color="#ebc254" />
      <stop offset="50%" stop-color="#ffdc70" />
      <stop offset="75%" stop-color="#dfaf38" />
      <stop offset="100%" stop-color="#b68322" />
    </linearGradient>

    <linearGradient id="pGoldSpecular" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fffce8" />
      <stop offset="40%" stop-color="#ffffff" />
      <stop offset="75%" stop-color="#fff4c2" />
      <stop offset="100%" stop-color="#f6d371" />
    </linearGradient>

    <linearGradient id="portoroBaseGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0a0c10" />
      <stop offset="35%" stop-color="#141720" />
      <stop offset="70%" stop-color="#1d222b" />
      <stop offset="100%" stop-color="#0e1015" />
    </linearGradient>
  </defs>

  <!-- 1. BASE OBSIDIAN MARBLE -->
  <rect width="{w}" height="{h}" fill="url(#portoroBaseGrad)" filter="url(#portoroStoneFilter)" />

  <!-- 2. SMOKY SLATE QUARTZ WAVES -->
  <g fill="none" opacity="0.25" stroke-linecap="round">
    <path d="{points_to_d(s1)}" stroke="#2c3545" stroke-width="45" filter="blur(20px)" />
    <path d="{points_to_d(s2)}" stroke="#262f3e" stroke-width="55" filter="blur(25px)" />
  </g>

  <!-- 3. DELICATE GOLD CRAQUELURE CAPILLARIES -->
  <g fill="none" stroke="#dcb75e" opacity="0.42" stroke-width="0.80" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(cap)}" />' for cap in capillaries)}
  </g>

  <!-- 4. INTRICATE MOLTEN GOLD NETWORK -->
  <g id="gold-arteries" filter="url(#goldGlowShadow)">
    {''.join(f'<path d="{poly}" fill="url(#pGoldBase)" />' for poly in gold_polys)}
    {''.join(f'<path d="{poly}" fill="url(#pGoldBody)" filter="url(#portoroGoldSparkle)" />' for poly in gold_polys)}
    {''.join(f'<path d="{c_poly}" fill="url(#pGoldSpecular)" opacity="0.95" />' for c_poly in crest_polys)}
  </g>
</svg>"""
    return svg


# ==============================================================================
# 3. BUILDER: WHITE CARRARA GOLD (Carrara marble with gold leaf & quartz)
# ==============================================================================
def build_white_carrara_gold(w=1440, h=900):
    """Replicates ref-white-carrara-gold.png with luminous Carrara, smoky quartz plumes, and sparkling gold leaf."""
    # Main gold fault line: sweeping meandering diagonal
    g1 = create_fracture_path((int(w * 0.16), -30), (w + 30, int(h * 0.62)), [
        (int(w * 0.26), int(h * 0.18)),
        (int(w * 0.50), int(h * 0.30)),
        (int(w * 0.74), int(h * 0.46)),
    ], depth=4, roughness=0.19, seed=701)

    # Tributaries
    g2 = create_fracture_path(g1[int(len(g1) * 0.40)], (int(w * 0.46), h + 30), [
        (int(w * 0.42), int(h * 0.60)),
        (int(w * 0.50), int(h * 0.80)),
    ], depth=3, roughness=0.20, seed=702)

    g3 = create_fracture_path(g1[int(len(g1) * 0.70)], (int(w * 0.84), h + 30), [
        (int(w * 0.80), int(h * 0.74))
    ], depth=3, roughness=0.19, seed=703)

    g4 = create_fracture_path((-30, int(h * 0.30)), g1[int(len(g1) * 0.20)], [
        (int(w * 0.08), int(h * 0.22))
    ], depth=3, roughness=0.18, seed=704)

    all_gold_veins = [g1, g2, g3, g4]

    def gold_w(t, rng):
        base = 8.5 + 5.5 * math.sin(t * math.pi * 3.2)
        return max(4.0, base + rng.uniform(-2.0, 4.0))

    def crest_w(t, rng):
        return max(1.8, gold_w(t, rng) * 0.35)

    gold_polys = [generate_ribbon_polygon(gv, gold_w, seed=i * 27) for i, gv in enumerate(all_gold_veins)]
    crest_polys = [generate_ribbon_polygon(gv, crest_w, offset_fn=lambda t, r: 0.9, seed=i * 41) for i, gv in enumerate(all_gold_veins)]

    # Rich sweeping smoky quartz plumes across Carrara white
    q1 = create_fracture_path((-30, int(h * 0.35)), (w + 30, int(h * 0.20)), [(int(w * 0.42), int(h * 0.32))], depth=3, roughness=0.14, seed=801)
    q2 = create_fracture_path((int(w * 0.22), -30), (int(w * 0.82), h + 30), [(int(w * 0.58), int(h * 0.52))], depth=3, roughness=0.15, seed=802)
    q3 = create_fracture_path((-30, int(h * 0.72)), (w + 30, int(h * 0.78)), [(int(w * 0.48), int(h * 0.68))], depth=3, roughness=0.14, seed=803)

    # Hairline dark mineral cracks accompanying gold
    mineral_hairlines = []
    rng = random.Random(999)
    for gv in all_gold_veins:
        threads = generate_craquelure_threads(gv, count=16, max_length=120, spread_dir=0, w_bounds=w, h_bounds=h, seed=rng.randint(1, 9999))
        mineral_hairlines.extend(threads)

    # Specular sparkling stars/dots along gold veins
    sparkle_dots = []
    for gv in all_gold_veins:
        for idx in range(3, len(gv) - 3, rng.randint(4, 8)):
            sparkle_dots.append(gv[idx])

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <!-- Carrara Marble Smoky Quartz Cloud Filter -->
    <filter id="carraraCloudFilter" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.005 0.008" numOctaves="4" seed="777" result="smoke" />
      <feColorMatrix type="matrix" values="
        0.58 0 0 0 0.58
        0 0.60 0 0 0.60
        0 0 0.64 0 0.64
        0 0 0 0.70 0" in="smoke" result="quartz" />
      <feBlend mode="multiply" in="SourceGraphic" in2="quartz" />
    </filter>

    <filter id="carraraGoldSparkle" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.16 0.16" numOctaves="3" seed="888" result="granule" />
      <feSpecularLighting in="granule" surfaceScale="2.2" specularConstant="1.5" specularExponent="24" lighting-color="#fffde0" result="specLight">
        <fePointLight x="{w * 0.55}" y="{h * 0.32}" z="160" />
      </feSpecularLighting>
      <feComposite in="specLight" in2="SourceAlpha" operator="in" result="clippedSpec" />
      <feComposite in="SourceGraphic" in2="clippedSpec" operator="arithmetic" k1="0" k2="1.0" k3="0.85" k4="0" />
    </filter>

    <linearGradient id="carraraBaseGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" />
      <stop offset="40%" stop-color="#f6f8fb" />
      <stop offset="75%" stop-color="#e9eef5" />
      <stop offset="100%" stop-color="#dde4ed" />
    </linearGradient>

    <linearGradient id="cGoldBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#6b4811" />
      <stop offset="40%" stop-color="#9d7120" />
      <stop offset="75%" stop-color="#c59434" />
      <stop offset="100%" stop-color="#553507" />
    </linearGradient>

    <linearGradient id="cGoldBody" x1="0%" y1="0%" x2="100%" y2="80%">
      <stop offset="0%" stop-color="#d4aa43" />
      <stop offset="30%" stop-color="#f2cb5e" />
      <stop offset="60%" stop-color="#ffe37a" />
      <stop offset="85%" stop-color="#e2b747" />
      <stop offset="100%" stop-color="#ba8d28" />
    </linearGradient>

    <linearGradient id="cGoldSpecular" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fffce8" />
      <stop offset="40%" stop-color="#ffffff" />
      <stop offset="80%" stop-color="#fff5c8" />
      <stop offset="100%" stop-color="#f6d577" />
    </linearGradient>
  </defs>

  <!-- 1. BASE CARRARA WHITE MARBLE -->
  <rect width="{w}" height="{h}" fill="url(#carraraBaseGrad)" filter="url(#carraraCloudFilter)" />

  <!-- 2. SMOKY QUARTZ PLUMES (Soft sweeping grey clouds) -->
  <g fill="none" stroke-linecap="round">
    <!-- Deep broad quartz plume -->
    <path d="{points_to_d(q1)}" stroke="#7b8d9f" stroke-width="70" opacity="0.24" filter="blur(22px)" />
    <path d="{points_to_d(q2)}" stroke="#6a7c8e" stroke-width="90" opacity="0.20" filter="blur(26px)" />
    <path d="{points_to_d(q3)}" stroke="#8394a5" stroke-width="60" opacity="0.18" filter="blur(20px)" />
    <!-- Sharper medium quartz veins -->
    <path d="{points_to_d(q1)}" stroke="#5e6e80" stroke-width="14" opacity="0.28" filter="blur(6px)" />
    <path d="{points_to_d(q2)}" stroke="#526274" stroke-width="16" opacity="0.25" filter="blur(7px)" />
  </g>

  <!-- 3. FINE MINERAL HAIRLINE CRACKS (Dark slate filaments) -->
  <g fill="none" stroke="#2b3644" opacity="0.58" stroke-width="0.85" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(hl)}" />' for hl in mineral_hairlines)}
  </g>

  <!-- 4. GOLD LEAF VEINS WITH GRANULAR SPARKLE -->
  <g id="carrara-gold-veins">
    {''.join(f'<path d="{poly}" fill="url(#cGoldBase)" />' for poly in gold_polys)}
    {''.join(f'<path d="{poly}" fill="url(#cGoldBody)" filter="url(#carraraGoldSparkle)" />' for poly in gold_polys)}
    {''.join(f'<path d="{c_poly}" fill="url(#cGoldSpecular)" opacity="0.95" />' for c_poly in crest_polys)}
  </g>

  <!-- 5. SPECULAR SPARKLE GLIMMER DOTS (Light flares on gold peaks) -->
  <g id="specular-glimmer-dots" fill="#ffffff" opacity="0.95">
    {''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.8" filter="blur(1px)" />' for x, y in sparkle_dots)}
    {''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.4" />' for x, y in sparkle_dots)}
  </g>
</svg>"""
    return svg


def main():
    print("Generating 3 replicated SVG backgrounds...")

    # 1. Celadon Cracked Stone
    celadon_svg = build_celadon_cracked_stone()
    p_celadon = ASSETS_DIR / "bg-celadon-cracked-stone.svg"
    p_celadon.write_text(celadon_svg, encoding="utf-8")
    (PENPOT_ASSETS / "bg-celadon-cracked-stone.svg").write_text(celadon_svg, encoding="utf-8")
    print(f"Saved {p_celadon}")

    # 2. Black Portoro Gold
    portoro_svg = build_black_portoro_gold()
    p_portoro = ASSETS_DIR / "bg-black-portoro-gold.svg"
    p_portoro.write_text(portoro_svg, encoding="utf-8")
    (PENPOT_ASSETS / "bg-black-portoro-gold.svg").write_text(portoro_svg, encoding="utf-8")
    print(f"Saved {p_portoro}")

    # 3. White Carrara Gold
    carrara_svg = build_white_carrara_gold()
    p_carrara = ASSETS_DIR / "bg-white-carrara-gold.svg"
    p_carrara.write_text(carrara_svg, encoding="utf-8")
    (PENPOT_ASSETS / "bg-white-carrara-gold.svg").write_text(carrara_svg, encoding="utf-8")
    print(f"Saved {p_carrara}")

    # Render PNG previews with Playwright
    print("Rendering high-res PNG previews via Chromium Playwright...")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})

        page.goto(p_celadon.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "bg-celadon-cracked-stone.png"))
        print("Rendered bg-celadon-cracked-stone.png")

        page.goto(p_portoro.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "bg-black-portoro-gold.png"))
        print("Rendered bg-black-portoro-gold.png")

        page.goto(p_carrara.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "bg-white-carrara-gold.png"))
        print("Rendered bg-white-carrara-gold.png")

        browser.close()

    print("All 3 replicated SVG backgrounds generated and rendered successfully!")


if __name__ == "__main__":
    main()
