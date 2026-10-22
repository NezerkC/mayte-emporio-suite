"""Procedural generator for Authentic Dual Split Kintsugi Marble (Black Nero Marquina & White Carrara).
Replicates reference image: split-black-white-gold-kintsugi.jpg
Outputs:
1. Full Desktop Canvas Texture (1440x900) -> design/assets/kintsugi-split-marble-full.svg
2. Portrait / Mobile Canvas Texture (800x1200) -> design/assets/kintsugi-split-marble-portrait.svg
3. Component Cards:
   - Retail Dark Marble Card (380x560) -> design/assets/kintsugi-card-retail.svg
   - Wholesale White Marble Card (380x560) -> design/assets/kintsugi-card-wholesale.svg
   - Dual-Split Hero Card (380x560) -> design/assets/kintsugi-card-split.svg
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


def create_fracture_path(start, end, control_points, depth=4, roughness=0.22, seed=42):
    """Generates jagged, brittle fractal cleavage line between two points."""
    rng = random.Random(seed)
    points = [start] + control_points + [end]

    for d in range(depth):
        new_pts = [points[0]]
        cur_rough = roughness / (1.35 ** d)
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length, dx / length

            # Random displacement perpendicular to segment
            disp = rng.uniform(-1.0, 1.0) * cur_rough * length
            # Slight random forward/backward shift
            tang = rng.uniform(-0.15, 0.15) * length

            mid_x = (x1 + x2) / 2 + nx * disp + (dx / length) * tang
            mid_y = (y1 + y2) / 2 + ny * disp + (dy / length) * tang

            new_pts.append((mid_x, mid_y))
            new_pts.append((x2, y2))
        points = new_pts
    return points


def points_to_d(pts):
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def generate_ribbon_polygon(pts, width_fn, offset_fn=None, seed=99):
    """Generates thick variable-width molten gold seam along fracture points."""
    rng = random.Random(seed)
    left_pts, right_pts = [], []
    n = len(pts)

    for i, (x, y) in enumerate(pts):
        px, py = pts[max(i - 1, 0)]
        qx, qy = pts[min(i + 1, n - 1)]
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
    """Generates delicate spiderweb micro-fissures radiating from fracture."""
    rng = random.Random(seed)
    lines = []
    n = len(source_pts)

    for _ in range(count):
        idx = rng.randint(5, n - 6)
        sx, sy = source_pts[idx]

        # Determine outward angle
        base_angle = -math.pi if spread_dir < 0 else 0.0
        angle = base_angle + rng.uniform(-0.9, 0.9)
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
# SVG DEFS & FILTERS (The heart of authentic marble and gold leaf)
# ==============================================================================
def get_svg_defs():
    return """
  <defs>
    <!-- Organic Marble Stone Turbulences -->
    <filter id="darkMarbleTexture" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.007 0.009" numOctaves="6" seed="101" result="noise" />
      <feColorMatrix type="matrix" values="
        0.18 0 0 0 0.04
        0 0.20 0 0 0.05
        0 0 0.24 0 0.07
        0 0 0 1 0" in="noise" result="tintedNoise" />
      <feBlend mode="overlay" in="SourceGraphic" in2="tintedNoise" />
    </filter>

    <filter id="whiteMarbleTexture" x="-10%" y="-10%" width="120%" height="120%">
      <feTurbulence type="fractalNoise" baseFrequency="0.006 0.008" numOctaves="5" seed="202" result="smoke" />
      <feColorMatrix type="matrix" values="
        0.55 0 0 0 0.65
        0 0.58 0 0 0.68
        0 0 0.62 0 0.72
        0 0 0 0.85 0" in="smoke" result="veinCloud" />
      <feBlend mode="multiply" in="SourceGraphic" in2="veinCloud" />
    </filter>

    <!-- Granular Gold Leaf / Molten Solder Sparkle Filter -->
    <filter id="goldLeafSparkle" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.18 0.18" numOctaves="4" seed="303" result="granule" />
      <feColorMatrix type="matrix" values="
        1 0 0 0 0
        0 0.85 0 0 0
        0 0 0.40 0 0
        0 0 0 1.5 0" in="granule" result="goldNoise" />
      <feSpecularLighting in="granule" surfaceScale="2.8" specularConstant="1.6" specularExponent="22" lighting-color="#fff8db" result="specLight">
        <fePointLight x="720" y="200" z="240" />
      </feSpecularLighting>
      <feComposite in="SourceGraphic" in2="specLight" operator="arithmetic" k1="0" k2="1.0" k3="0.85" k4="0" result="litGold" />
      <feBlend mode="screen" in="litGold" in2="goldNoise" />
    </filter>

    <!-- Drop Shadows for 3D Solder Overhang -->
    <filter id="seamShadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="-3" dy="2" stdDeviation="4" flood-color="#020305" flood-opacity="0.85" />
      <feDropShadow dx="3" dy="2" stdDeviation="3.5" flood-color="#1b1204" flood-opacity="0.45" />
    </filter>

    <filter id="branchShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="-1.5" dy="1.5" stdDeviation="2" flood-color="#000000" flood-opacity="0.75" />
    </filter>

    <!-- Gold Gradients -->
    <linearGradient id="goldDeepBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#644211" />
      <stop offset="30%" stop-color="#8c5f1c" />
      <stop offset="65%" stop-color="#af812d" />
      <stop offset="100%" stop-color="#5a370b" />
    </linearGradient>

    <linearGradient id="goldBodyShimmer" x1="0%" y1="0%" x2="100%" y2="80%">
      <stop offset="0%" stop-color="#c99f3b" />
      <stop offset="25%" stop-color="#e9c86a" />
      <stop offset="50%" stop-color="#ffd878" />
      <stop offset="75%" stop-color="#d6a943" />
      <stop offset="100%" stop-color="#b08328" />
    </linearGradient>

    <linearGradient id="goldSpecularCrest" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fff9df" />
      <stop offset="35%" stop-color="#ffffff" />
      <stop offset="70%" stop-color="#fff2be" />
      <stop offset="100%" stop-color="#f5d06d" />
    </linearGradient>

    <linearGradient id="darkStoneGradient" x1="0%" y1="0%" x2="70%" y2="100%">
      <stop offset="0%" stop-color="#0a0c10" />
      <stop offset="35%" stop-color="#141820" />
      <stop offset="70%" stop-color="#1d222b" />
      <stop offset="100%" stop-color="#111419" />
    </linearGradient>

    <linearGradient id="whiteStoneGradient" x1="20%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fdfdfd" />
      <stop offset="40%" stop-color="#f3f5f8" />
      <stop offset="75%" stop-color="#e4e8ef" />
      <stop offset="100%" stop-color="#d9dee7" />
    </linearGradient>
  </defs>
"""


# ==============================================================================
# BUILDER: WIDESCREEN DESKTOP SPLIT MARBLE (1440x900)
# ==============================================================================
def build_desktop_texture(w=1440, h=900):
    start = (int(w * 0.58), -30)
    end = (int(w * 0.38), h + 30)
    controls = [
        (int(w * 0.54), int(h * 0.22)),
        (int(w * 0.49), int(h * 0.44)),
        (int(w * 0.46), int(h * 0.65)),
        (int(w * 0.42), int(h * 0.82)),
    ]
    main_pts = create_fracture_path(start, end, controls, depth=4, roughness=0.18, seed=2026)

    # Polygons
    left_poly_pts = [(-50, -50)] + main_pts + [(-50, h + 50)]
    right_poly_pts = [(w + 50, -50)] + main_pts + [(w + 50, h + 50)]

    left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly_pts) + " Z"
    right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly_pts) + " Z"

    # Seam ribbons
    def main_w(t, rng):
        # Organic swelling from 14px to 32px with rocky pinch points
        base = 20.0 + 8.0 * math.sin(t * math.pi * 3.5)
        return max(9.0, base + rng.uniform(-4.0, 7.0))

    def crest_w(t, rng):
        return max(3.0, (14.0 + 5.0 * math.sin(t * math.pi * 3.5)) * 0.45 + rng.uniform(-1.0, 2.0))

    seam_shadow_poly = generate_ribbon_polygon(main_pts, lambda t, r: main_w(t, r) + 5.0, offset_fn=lambda t, r: -2.0, seed=12)
    seam_gold_poly = generate_ribbon_polygon(main_pts, main_w, seed=34)
    seam_crest_poly = generate_ribbon_polygon(main_pts, crest_w, offset_fn=lambda t, r: 1.5, seed=56)

    # Secondary Branch Fractures (Tributaries)
    # Branch 1: High Left (shooting into dark marble)
    b1_start = main_pts[int(len(main_pts) * 0.20)]
    b1_pts = create_fracture_path(b1_start, (int(w * 0.18), int(h * 0.14)), [(int(w * 0.35), int(h * 0.16))], depth=3, roughness=0.20, seed=101)
    b1_sub = create_fracture_path(b1_pts[int(len(b1_pts) * 0.55)], (int(w * 0.12), int(h * 0.26)), [], depth=2, roughness=0.22, seed=102)

    # Branch 2: Mid Left
    b2_start = main_pts[int(len(main_pts) * 0.48)]
    b2_pts = create_fracture_path(b2_start, (int(w * 0.10), int(h * 0.52)), [(int(w * 0.28), int(h * 0.46))], depth=3, roughness=0.22, seed=201)

    # Branch 3: Lower Left
    b3_start = main_pts[int(len(main_pts) * 0.75)]
    b3_pts = create_fracture_path(b3_start, (int(w * 0.08), int(h * 0.85)), [(int(w * 0.22), int(h * 0.76))], depth=3, roughness=0.20, seed=301)

    # Branch 4: High Right (shooting into white marble)
    b4_start = main_pts[int(len(main_pts) * 0.28)]
    b4_pts = create_fracture_path(b4_start, (int(w * 0.82), int(h * 0.22)), [(int(w * 0.68), int(h * 0.26))], depth=3, roughness=0.18, seed=401)

    # Branch 5: Mid-Low Right
    b5_start = main_pts[int(len(main_pts) * 0.62)]
    b5_pts = create_fracture_path(b5_start, (int(w * 0.88), int(h * 0.72)), [(int(w * 0.64), int(h * 0.66))], depth=3, roughness=0.20, seed=501)

    # Craquelure capillary threads
    craquelure_dark = generate_craquelure_threads(main_pts, count=70, max_length=130, spread_dir=-1, w_bounds=w, h_bounds=h, seed=601)
    craquelure_white = generate_craquelure_threads(main_pts, count=55, max_length=110, spread_dir=1, w_bounds=w, h_bounds=h, seed=602)

    # White marble smoky quartz veins (soft organic grey strokes)
    vein_q1 = create_fracture_path((int(w * 0.65), -20), (int(w * 0.95), int(h * 0.65)), [(int(w * 0.82), int(h * 0.3))], depth=3, roughness=0.14, seed=701)
    vein_q2 = create_fracture_path((int(w * 0.55), int(h * 0.45)), (int(w * 0.85), int(h * 0.95)), [(int(w * 0.72), int(h * 0.7))], depth=3, roughness=0.16, seed=702)

    # Build SVG content
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_svg_defs()}

  <!-- BASE SLABS -->
  <g id="marble-base-slabs">
    <!-- Dark Marble Slab (Left - Retail Obsidian) -->
    <path d="{left_d}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleTexture)" />
    
    <!-- White Marble Slab (Right - Wholesale Carrara) -->
    <path d="{right_d}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleTexture)" />
    
    <!-- Smoky Quartz Swirls on White Marble -->
    <g opacity="0.32" stroke="#8793a5" fill="none" stroke-linecap="round">
      <path d="{points_to_d(vein_q1)}" stroke-width="8" filter="url(#branchShadow)" opacity="0.4" />
      <path d="{points_to_d(vein_q1)}" stroke-width="3" />
      <path d="{points_to_d(vein_q2)}" stroke-width="6" opacity="0.35" />
      <path d="{points_to_d(vein_q2)}" stroke-width="2.5" />
    </g>
  </g>

  <!-- CRAQUELURE SPIDERWEB CAPILLARIES (Delicate fine gold & calcite hair-threads) -->
  <g id="craquelure-web" fill="none" stroke-linecap="round">
    <!-- Dark slab gold micro-fissures -->
    <g stroke="#dcb75e" opacity="0.38" stroke-width="0.8">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_dark)}
    </g>
    <!-- White slab gold micro-fissures -->
    <g stroke="#c79b3c" opacity="0.45" stroke-width="0.75">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_white)}
    </g>
  </g>

  <!-- SECONDARY BRANCH VEINS (Tributaries) -->
  <g id="branch-veins" fill="none" stroke-linecap="round" filter="url(#branchShadow)">
    <!-- Branch 1 (Dark slab upper) -->
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldDeepBase)" stroke-width="7" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="4.5" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.8" />
    <path d="{points_to_d(b1_sub)}" stroke="url(#goldBodyShimmer)" stroke-width="2.5" />
    <path d="{points_to_d(b1_sub)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />

    <!-- Branch 2 (Dark slab middle) -->
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldDeepBase)" stroke-width="6" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.8" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.5" />

    <!-- Branch 3 (Dark slab lower) -->
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldDeepBase)" stroke-width="5.5" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.2" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.3" />

    <!-- Branch 4 (White slab upper) -->
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldDeepBase)" stroke-width="5" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.2" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.3" />

    <!-- Branch 5 (White slab lower) -->
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldDeepBase)" stroke-width="4.5" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="2.8" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.1" />
  </g>

  <!-- MAIN KINTSUGI CENTRAL SEAM (Heavy Molten Solder with Granular Sparkle & 3D Bevel) -->
  <g id="kintsugi-main-seam">
    <!-- Cast Shadow Crevice -->
    <path d="{seam_shadow_poly}" fill="#050608" opacity="0.9" filter="url(#seamShadow)" />
    <!-- Deep Amber-Bronze Solder Foundation -->
    <path d="{seam_gold_poly}" fill="url(#goldDeepBase)" />
    <!-- Granular Molten Gold Leaf Body -->
    <path d="{seam_gold_poly}" fill="url(#goldBodyShimmer)" filter="url(#goldLeafSparkle)" opacity="0.95" />
    <!-- Sunlit Specular Apex Crest -->
    <path d="{seam_crest_poly}" fill="url(#goldSpecularCrest)" opacity="0.9" />
  </g>
</svg>"""
    return svg


# ==============================================================================
# BUILDER: PORTRAIT / MOBILE SPLIT MARBLE (800x1200) - Exact match to photo
# ==============================================================================
def build_portrait_texture(w=800, h=1200):
    start = (int(w * 0.68), -30)
    end = (int(w * 0.22), h + 30)
    controls = [
        (int(w * 0.62), int(h * 0.20)),
        (int(w * 0.54), int(h * 0.42)),
        (int(w * 0.42), int(h * 0.65)),
        (int(w * 0.30), int(h * 0.85)),
    ]
    main_pts = create_fracture_path(start, end, controls, depth=4, roughness=0.19, seed=808)

    left_poly_pts = [(-50, -50)] + main_pts + [(-50, h + 50)]
    right_poly_pts = [(w + 50, -50)] + main_pts + [(w + 50, h + 50)]

    left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly_pts) + " Z"
    right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly_pts) + " Z"

    def main_w(t, rng):
        base = 22.0 + 9.0 * math.sin(t * math.pi * 3.2)
        return max(10.0, base + rng.uniform(-4.0, 8.0))

    def crest_w(t, rng):
        return max(3.5, (16.0 + 6.0 * math.sin(t * math.pi * 3.2)) * 0.45 + rng.uniform(-1.0, 2.0))

    seam_shadow_poly = generate_ribbon_polygon(main_pts, lambda t, r: main_w(t, r) + 6.0, offset_fn=lambda t, r: -2.5, seed=12)
    seam_gold_poly = generate_ribbon_polygon(main_pts, main_w, seed=34)
    seam_crest_poly = generate_ribbon_polygon(main_pts, crest_w, offset_fn=lambda t, r: 1.8, seed=56)

    # Tributaries
    b1_start = main_pts[int(len(main_pts) * 0.16)]
    b1_pts = create_fracture_path(b1_start, (int(w * 0.16), int(h * 0.12)), [(int(w * 0.38), int(h * 0.14))], depth=3, roughness=0.22, seed=901)
    b1_sub = create_fracture_path(b1_pts[int(len(b1_pts) * 0.50)], (int(w * 0.08), int(h * 0.24)), [], depth=2, roughness=0.24, seed=902)

    b2_start = main_pts[int(len(main_pts) * 0.44)]
    b2_pts = create_fracture_path(b2_start, (int(w * 0.08), int(h * 0.50)), [(int(w * 0.26), int(h * 0.45))], depth=3, roughness=0.22, seed=903)

    b3_start = main_pts[int(len(main_pts) * 0.72)]
    b3_pts = create_fracture_path(b3_start, (int(w * 0.06), int(h * 0.88)), [(int(w * 0.18), int(h * 0.78))], depth=3, roughness=0.20, seed=904)

    # Right tributaries
    b4_start = main_pts[int(len(main_pts) * 0.25)]
    b4_pts = create_fracture_path(b4_start, (int(w * 0.88), int(h * 0.24)), [(int(w * 0.75), int(h * 0.26))], depth=3, roughness=0.18, seed=905)

    b5_start = main_pts[int(len(main_pts) * 0.60)]
    b5_pts = create_fracture_path(b5_start, (int(w * 0.92), int(h * 0.75)), [(int(w * 0.68), int(h * 0.68))], depth=3, roughness=0.20, seed=906)

    craquelure_dark = generate_craquelure_threads(main_pts, count=85, max_length=150, spread_dir=-1, w_bounds=w, h_bounds=h, seed=910)
    craquelure_white = generate_craquelure_threads(main_pts, count=65, max_length=130, spread_dir=1, w_bounds=w, h_bounds=h, seed=911)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_svg_defs()}

  <g id="marble-base-slabs">
    <path d="{left_d}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleTexture)" />
    <path d="{right_d}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleTexture)" />
  </g>

  <g id="craquelure-web" fill="none" stroke-linecap="round">
    <g stroke="#dcb75e" opacity="0.38" stroke-width="0.85">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_dark)}
    </g>
    <g stroke="#c79b3c" opacity="0.45" stroke-width="0.80">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_white)}
    </g>
  </g>

  <g id="branch-veins" fill="none" stroke-linecap="round" filter="url(#branchShadow)">
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldDeepBase)" stroke-width="7.5" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="4.8" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.8" />
    <path d="{points_to_d(b1_sub)}" stroke="url(#goldBodyShimmer)" stroke-width="2.8" />
    <path d="{points_to_d(b1_sub)}" stroke="url(#goldSpecularCrest)" stroke-width="1.1" />

    <path d="{points_to_d(b2_pts)}" stroke="url(#goldDeepBase)" stroke-width="6.5" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="4.0" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.5" />

    <path d="{points_to_d(b3_pts)}" stroke="url(#goldDeepBase)" stroke-width="6.0" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.5" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.3" />

    <path d="{points_to_d(b4_pts)}" stroke="url(#goldDeepBase)" stroke-width="5.5" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.5" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.3" />

    <path d="{points_to_d(b5_pts)}" stroke="url(#goldDeepBase)" stroke-width="5.0" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.0" filter="url(#goldLeafSparkle)" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.2" />
  </g>

  <g id="kintsugi-main-seam">
    <path d="{seam_shadow_poly}" fill="#050608" opacity="0.9" filter="url(#seamShadow)" />
    <path d="{seam_gold_poly}" fill="url(#goldDeepBase)" />
    <path d="{seam_gold_poly}" fill="url(#goldBodyShimmer)" filter="url(#goldLeafSparkle)" opacity="0.95" />
    <path d="{seam_crest_poly}" fill="url(#goldSpecularCrest)" opacity="0.9" />
  </g>
</svg>"""
    return svg


# ==============================================================================
# BUILDER: COMPONENT PRODUCT CARDS (380x560)
# 1. Dark Marble Card (Retail)
# 2. White Marble Card (Wholesale)
# 3. Dual-Split Hero Card (Hybrid / Feature)
# ==============================================================================
def build_card_svg(variant="split", w=380, h=560):
    """Generates fully styled component card using the marble stone system."""
    rx = 24  # rounded card corners

    if variant == "split":
        # Dual split seam running through the card
        start = (int(w * 0.65), -20)
        end = (int(w * 0.35), h + 20)
        controls = [(int(w * 0.58), int(h * 0.35)), (int(w * 0.45), int(h * 0.68))]
        main_pts = create_fracture_path(start, end, controls, depth=3, roughness=0.18, seed=44)

        left_poly = [(-20, -20)] + main_pts + [(-20, h + 20)]
        right_poly = [(w + 20, -20)] + main_pts + [(w + 20, h + 20)]

        left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly) + " Z"
        right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly) + " Z"

        seam_shadow = generate_ribbon_polygon(main_pts, lambda t, r: 16.0, offset_fn=lambda t, r: -1.8, seed=12)
        seam_gold = generate_ribbon_polygon(main_pts, lambda t, r: 12.0, seed=34)
        seam_crest = generate_ribbon_polygon(main_pts, lambda t, r: 4.5, offset_fn=lambda t, r: 1.2, seed=56)

        stone_content = f"""
    <path d="{left_d}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleTexture)" />
    <path d="{right_d}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleTexture)" />
    <g id="card-seam">
      <path d="{seam_shadow}" fill="#050608" opacity="0.85" filter="url(#seamShadow)" />
      <path d="{seam_gold}" fill="url(#goldDeepBase)" />
      <path d="{seam_gold}" fill="url(#goldBodyShimmer)" filter="url(#goldLeafSparkle)" />
      <path d="{seam_crest}" fill="url(#goldSpecularCrest)" />
    </g>
"""
        card_stroke = "url(#goldBodyShimmer)"
        title_color = "#ffffff"
        sku_color = "#e2c068"
        price_color = "#ffffff"

    elif variant == "retail":
        # Pure Nero Marquina with diagonal gold crack in corner
        c_start = (int(w * 0.95), -10)
        c_end = (w + 10, int(h * 0.32))
        c_pts = create_fracture_path(c_start, c_end, [(int(w * 0.88), int(h * 0.16))], depth=3, roughness=0.20, seed=55)
        seam_gold = generate_ribbon_polygon(c_pts, lambda t, r: 10.0, seed=77)
        seam_crest = generate_ribbon_polygon(c_pts, lambda t, r: 3.5, offset_fn=lambda t, r: 1.0, seed=88)

        stone_content = f"""
    <rect width="{w}" height="{h}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleTexture)" />
    <g id="card-corner-vein">
      <path d="{seam_gold}" fill="url(#goldBodyShimmer)" filter="url(#goldLeafSparkle)" />
      <path d="{seam_crest}" fill="url(#goldSpecularCrest)" />
    </g>
"""
        card_stroke = "rgba(218, 175, 78, 0.45)"
        title_color = "#ffffff"
        sku_color = "#e2c068"
        price_color = "#ffffff"

    else:  # wholesale
        # Pure White Carrara with gold capillary crack
        c_start = (-10, int(h * 0.18))
        c_end = (int(w * 0.35), -10)
        c_pts = create_fracture_path(c_start, c_end, [(int(w * 0.12), int(h * 0.08))], depth=3, roughness=0.20, seed=66)
        seam_gold = generate_ribbon_polygon(c_pts, lambda t, r: 9.0, seed=78)
        seam_crest = generate_ribbon_polygon(c_pts, lambda t, r: 3.0, offset_fn=lambda t, r: 1.0, seed=89)

        stone_content = f"""
    <rect width="{w}" height="{h}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleTexture)" />
    <g id="card-corner-vein">
      <path d="{seam_gold}" fill="url(#goldBodyShimmer)" filter="url(#goldLeafSparkle)" />
      <path d="{seam_crest}" fill="url(#goldSpecularCrest)" />
    </g>
"""
        card_stroke = "rgba(180, 140, 50, 0.5)"
        title_color = "#14171d"
        sku_color = "#8b6419"
        price_color = "#0e1116"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_svg_defs()}

  <clipPath id="cardClip">
    <rect x="0" y="0" width="{w}" height="{h}" rx="{rx}" ry="{rx}" />
  </clipPath>

  <!-- CLIPPED STONE CARD BODY -->
  <g clip-path="url(#cardClip)">
    {stone_content}

    <!-- Glassmorphic Content Panels (Drive-to-Store UI) -->
    <!-- Product Image Placeholder Frame -->
    <rect x="18" y="68" width="344" height="200" rx="16" fill="rgba(10, 14, 20, 0.35)" stroke="rgba(255, 255, 255, 0.12)" stroke-dasharray="4 4" />
    <text x="190" y="174" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="12" font-weight="700" fill="rgba(240, 240, 240, 0.65)" letter-spacing="2" text-anchor="middle">FOTO DEL PRODUCTO</text>

    <!-- Top Badge Row -->
    <!-- In Stock Pill -->
    <rect x="18" y="18" width="154" height="32" rx="16" fill="rgba(6, 40, 24, 0.75)" stroke="#10b981" stroke-width="1.2" />
    <circle cx="32" cy="34" r="4.5" fill="#10b981" />
    <text x="44" y="38" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="800" fill="#34d399" letter-spacing="0.5">EN STOCK EN TIENDA</text>

    <!-- Aisle / Quantity Badge -->
    <rect x="238" y="18" width="124" height="32" rx="16" fill="rgba(15, 20, 28, 0.75)" stroke="rgba(255, 255, 255, 0.15)" stroke-width="1" />
    <text x="300" y="38" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="600" fill="#e2e8f0" text-anchor="middle">Pasillo 2 · 48 un.</text>

    <!-- Product Details -->
    <text x="20" y="296" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="800" fill="{sku_color}" letter-spacing="1.5">SKU: MAYTE-9021 · LÍNEA HOGAR</text>
    <text x="20" y="324" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="20" font-weight="900" fill="{title_color}">Set Tazas Cerámica Marquina</text>

    <!-- Dual Pricing Box (Frosted Acrylic) -->
    <rect x="18" y="344" width="344" height="92" rx="14" fill="rgba(10, 14, 20, 0.65)" stroke="rgba(218, 175, 78, 0.3)" stroke-width="1" />
    
    <!-- Detalle Price -->
    <text x="36" y="370" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="700" fill="#94a3b8" letter-spacing="1">PRECIO DETALLE</text>
    <text x="36" y="406" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="28" font-weight="900" fill="#ffffff">$4.990</text>
    <text x="36" y="424" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="500" fill="#64748b">c/u de 1 a 2 un.</text>

    <!-- Mayorista Badge + Price -->
    <rect x="204" y="358" width="76" height="18" rx="9" fill="rgba(218, 175, 78, 0.25)" stroke="rgba(218, 175, 78, 0.6)" stroke-width="0.8" />
    <text x="242" y="371" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="9" font-weight="800" fill="#f6d57b" letter-spacing="1" text-anchor="middle">MAYORISTA</text>
    <text x="204" y="406" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="28" font-weight="900" fill="#f6d57b">$3.290</text>
    <text x="204" y="424" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="600" fill="#fcd34d">Desde 3 un. surtidas</text>

    <!-- Verified Timestamp -->
    <text x="190" y="460" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="500" fill="#cbd5e1" text-anchor="middle">✓ Stock y precio verificados hoy a las 11:30 hrs</text>

    <!-- WhatsApp CTA Button -->
    <rect x="18" y="480" width="344" height="54" rx="14" fill="url(#goldBodyShimmer)" filter="url(#branchShadow)" />
    <text x="190" y="513" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="14" font-weight="900" fill="#201504" letter-spacing="1" text-anchor="middle">APARTAR Y RETIRAR EN TIENDA</text>
  </g>

  <!-- Card Border -->
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" ry="{rx}" fill="none" stroke="{card_stroke}" stroke-width="1.8" />
</svg>"""
    return svg


def main():
    print("Generating authentic Dual Split Kintsugi Marble assets...")

    # 1. Desktop Background
    desktop_svg = build_desktop_texture()
    desktop_path = ASSETS_DIR / "kintsugi-split-marble-full.svg"
    desktop_path.write_text(desktop_svg, encoding="utf-8")
    (PENPOT_ASSETS / "kintsugi-split-marble-full.svg").write_text(desktop_svg, encoding="utf-8")
    print(f"Saved {desktop_path}")

    # 2. Portrait / Mobile Background (Exact match to photo)
    portrait_svg = build_portrait_texture()
    portrait_path = ASSETS_DIR / "kintsugi-split-marble-portrait.svg"
    portrait_path.write_text(portrait_svg, encoding="utf-8")
    (PENPOT_ASSETS / "kintsugi-split-marble-portrait.svg").write_text(portrait_svg, encoding="utf-8")
    print(f"Saved {portrait_path}")

    # 3. Component Cards
    for variant in ["split", "retail", "wholesale"]:
        card_svg = build_card_svg(variant)
        c_path = ASSETS_DIR / f"kintsugi-card-{variant}.svg"
        c_path.write_text(card_svg, encoding="utf-8")
        (PENPOT_ASSETS / f"kintsugi-card-{variant}.svg").write_text(card_svg, encoding="utf-8")
        print(f"Saved {c_path}")

    # 4. Render PNG previews using Playwright
    print("Rendering high-res PNG previews via Chromium Playwright...")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        # Render Desktop Texture
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(desktop_path.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "kintsugi-split-marble-full.png"))
        print("Rendered kintsugi-split-marble-full.png")

        # Render Portrait Texture
        page.set_viewport_size({"width": 800, "height": 1200})
        page.goto(portrait_path.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "kintsugi-split-marble-portrait.png"))
        print("Rendered kintsugi-split-marble-portrait.png")

        # Render Cards
        for variant in ["split", "retail", "wholesale"]:
            c_svg_path = ASSETS_DIR / f"kintsugi-card-{variant}.svg"
            page.set_viewport_size({"width": 380, "height": 560})
            page.goto(c_svg_path.as_uri())
            page.screenshot(path=str(PREVIEWS_DIR / f"kintsugi-card-{variant}.png"))
            print(f"Rendered kintsugi-card-{variant}.png")

        browser.close()

    print("All assets and previews generated successfully!")


if __name__ == "__main__":
    main()
