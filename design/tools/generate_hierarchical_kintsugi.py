"""Procedural generator for Photorealistic Hierarchical Kintsugi Marble.
Implements:
1. 6-Tier Crack Hierarchy:
   - Tier 0: Master Cleavage Fault (22-30px, rough molten gold solder with 3D bevel & shadow)
   - Tier 1: Major Arteries (10-15px, secondary structural faults)
   - Tier 2: Medium Fissures (5-8px, plate-dividing branches)
   - Tier 3: Minor Fractures (2.5-4.2px, angular offshoots)
   - Tier 4: Micro-Cracks (1.2-1.8px, crisp mineral fractures)
   - Tier 5: Capillary Hairlines (0.5-0.8px, delicate craquelure spiderweb)
2. True Rock & Gold Roughness:
   - Fractal micro-jitter on polyline coordinates
   - SVG feDisplacementMap filter for eroded gold foil boundaries
   - Granular crystalline specular sparkle (feTurbulence + feSpecularLighting)
3. Sector Lighting & Plate Shading:
   - Distinct stone sector illumination (polished sheen vs. deep obsidian recesses)
   - Directional ambient occlusion shadows + stone rim edge highlights along fractures
Outputs:
- design/assets/bg-black-portoro-gold.svg (Updated with 6-tier hierarchy & sector lighting)
- design/assets/kintsugi-split-marble-full.svg (Updated with 6-tier hierarchy & sector lighting)
- design/assets/bg-white-carrara-gold.svg (Updated with 6-tier hierarchy & sector lighting)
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


def create_fracture_path(start, end, control_points, depth=5, roughness=0.22, seed=42):
    """Generates fractal brittle stone cleavage with high-frequency micro-roughness."""
    rng = random.Random(seed)
    points = [start] + control_points + [end]

    for d in range(depth):
        new_pts = [points[0]]
        cur_rough = roughness / (1.22 ** d)
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length, dx / length

            # Perpendicular displacement with mineral angularity
            disp = rng.choice([-1, 1]) * rng.uniform(0.15, 1.0) * cur_rough * length
            # Tangential jitter
            tang = rng.uniform(-0.10, 0.10) * length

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


def generate_rough_ribbon_polygon(pts, width_fn, offset_fn=None, seed=99):
    """Generates organic variable-width ribbon with rugged stone edge serrations."""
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
        # Add high-frequency jagged width oscillation (eroded rock boundary)
        jitter = rng.uniform(0.82, 1.25)
        base_w = width_fn(t, rng) * jitter
        off = offset_fn(t, rng) if offset_fn else 0.0

        cx = x + nx * off
        cy = y + ny * off

        left_pts.append((cx + nx * (base_w / 2), cy + ny * (base_w / 2)))
        right_pts.append((cx - nx * (base_w / 2), cy - ny * (base_w / 2)))

    poly = left_pts + right_pts[::-1]
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in poly) + " Z"


def generate_capillaries(source_pts, count, max_length, w_bounds, h_bounds, seed=777):
    """Generates delicate craquelure capillary filaments branching outwards."""
    rng = random.Random(seed)
    lines = []
    n = len(source_pts)

    for _ in range(count):
        idx = rng.randint(2, n - 3)
        sx, sy = source_pts[idx]

        angle = rng.uniform(0, 2 * math.pi)
        cur_len = rng.uniform(18, max_length)

        cur_x, cur_y = sx, sy
        path = [(cur_x, cur_y)]
        steps = rng.randint(3, 7)
        step_len = cur_len / steps

        for _ in range(steps):
            angle += rng.uniform(-0.5, 0.5)
            cur_x += math.cos(angle) * step_len
            cur_y += math.sin(angle) * step_len
            if 0 <= cur_x <= w_bounds and 0 <= cur_y <= h_bounds:
                path.append((cur_x, cur_y))

        if len(path) > 1:
            lines.append(path)
    return lines


# ==============================================================================
# SVG DEFS & SHADERS FOR 6-TIER REALISM & ROUGHNESS
# ==============================================================================
def get_advanced_svg_defs(w, h, theme="portoro"):
    return f"""
  <defs>
    <!-- 1. ROCK ROUGHNESS FILTER (Displaces path edges to look like chipped stone) -->
    <filter id="rockRoughnessFilter" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.22 0.22" numOctaves="4" seed="123" result="roughNoise" />
      <feDisplacementMap in="SourceGraphic" in2="roughNoise" scale="3.2" xChannelSelector="R" yChannelSelector="G" result="displaced" />
      <feSpecularLighting in="roughNoise" surfaceScale="2.8" specularConstant="1.6" specularExponent="24" lighting-color="#fff8db" result="specLight">
        <fePointLight x="{w * 0.45}" y="{h * 0.35}" z="200" />
      </feSpecularLighting>
      <feComposite in="specLight" in2="SourceAlpha" operator="in" result="clippedSpec" />
      <feComposite in="displaced" in2="clippedSpec" operator="arithmetic" k1="0" k2="1.0" k3="0.85" k4="0" />
    </filter>

    <!-- 2. AMBIENT OCCLUSION & DROP SHADOW FOR FRACTURES -->
    <filter id="deepCreviceShadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="-3" dy="3" stdDeviation="5" flood-color="#000000" flood-opacity="0.95" />
      <feDropShadow dx="2" dy="-1" stdDeviation="2" flood-color="#1b1204" flood-opacity="0.40" />
    </filter>

    <filter id="branchShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="-1.5" dy="2" stdDeviation="3" flood-color="#000000" flood-opacity="0.85" />
    </filter>

    <!-- 3. STONE MARBLING NOISE FILTERS (userSpaceOnUse to eliminate any seams) -->
    <filter id="portoroStoneNoise" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.005 0.008" numOctaves="5" seed="555" result="noise" />
      <feColorMatrix type="matrix" values="
        0.18 0 0 0 0.05
        0 0.20 0 0 0.06
        0 0 0.24 0 0.07
        0 0 0 0.90 0" in="noise" result="slateCloud" />
      <feBlend mode="screen" in="SourceGraphic" in2="slateCloud" />
    </filter>

    <filter id="carraraStoneNoise" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.004 0.007" numOctaves="4" seed="777" result="smoke" />
      <feColorMatrix type="matrix" values="
        0.58 0 0 0 0.58
        0 0.60 0 0 0.60
        0 0 0.64 0 0.64
        0 0 0 0.70 0" in="smoke" result="quartz" />
      <feBlend mode="multiply" in="SourceGraphic" in2="quartz" />
    </filter>

    <!-- 4. GOLD GRADIENTS -->
    <linearGradient id="goldDeepBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#553406" />
      <stop offset="30%" stop-color="#7a4e10" />
      <stop offset="65%" stop-color="#a47522" />
      <stop offset="100%" stop-color="#4e2e05" />
    </linearGradient>

    <linearGradient id="goldBodyShimmer" x1="0%" y1="0%" x2="100%" y2="80%">
      <stop offset="0%" stop-color="#c99f3b" />
      <stop offset="25%" stop-color="#ebb94a" />
      <stop offset="50%" stop-color="#ffd566" />
      <stop offset="75%" stop-color="#dfa837" />
      <stop offset="100%" stop-color="#b88320" />
    </linearGradient>

    <linearGradient id="goldSpecularCrest" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fffce8" />
      <stop offset="35%" stop-color="#ffffff" />
      <stop offset="75%" stop-color="#fff4c2" />
      <stop offset="100%" stop-color="#f6d371" />
    </linearGradient>

    <!-- 5. STONE SECTOR LIGHTING (Radial highlights across distinct broken plates) -->
    <radialGradient id="sectorLightA" cx="30%" cy="25%" r="45%">
      <stop offset="0%" stop-color="#2d3748" stop-opacity="0.55" />
      <stop offset="60%" stop-color="#1a202c" stop-opacity="0.25" />
      <stop offset="100%" stop-color="#0a0c10" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="sectorLightB" cx="75%" cy="30%" r="50%">
      <stop offset="0%" stop-color="#3b4859" stop-opacity="0.45" />
      <stop offset="70%" stop-color="#1a202c" stop-opacity="0.15" />
      <stop offset="100%" stop-color="#0a0c10" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="sectorLightC" cx="25%" cy="75%" r="45%">
      <stop offset="0%" stop-color="#28323f" stop-opacity="0.50" />
      <stop offset="65%" stop-color="#141820" stop-opacity="0.20" />
      <stop offset="100%" stop-color="#0a0c10" stop-opacity="0" />
    </radialGradient>

    <radialGradient id="sectorLightD" cx="70%" cy="80%" r="55%">
      <stop offset="0%" stop-color="#323e4e" stop-opacity="0.40" />
      <stop offset="70%" stop-color="#161b22" stop-opacity="0.15" />
      <stop offset="100%" stop-color="#0a0c10" stop-opacity="0" />
    </radialGradient>

    <linearGradient id="portoroStoneBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090b0e" />
      <stop offset="35%" stop-color="#12151b" />
      <stop offset="70%" stop-color="#1a1e27" />
      <stop offset="100%" stop-color="#0b0d11" />
    </linearGradient>

    <linearGradient id="carraraStoneBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" />
      <stop offset="35%" stop-color="#f5f7fa" />
      <stop offset="70%" stop-color="#e8ecf3" />
      <stop offset="100%" stop-color="#dce3ec" />
    </linearGradient>
  </defs>
"""


# ==============================================================================
# 1. GENERATOR: BLACK PORTORO GOLD WITH 6-TIER CRACK HIERARCHY & SECTOR LIGHTING
# ==============================================================================
def build_hierarchical_portoro(w=1440, h=900):
    """Generates authentic Portoro marble with 6 descending crack tiers, rough jagged gold, and sector lighting."""

    # TIER 0: MASTER SEAM (The primary tectonic fault line)
    t0_start = (-30, int(h * 0.15))
    t0_end = (int(w * 0.62), h + 30)
    t0_controls = [
        (int(w * 0.18), int(h * 0.22)),
        (int(w * 0.32), int(h * 0.44)),
        (int(w * 0.46), int(h * 0.70)),
    ]
    t0 = create_fracture_path(t0_start, t0_end, t0_controls, depth=5, roughness=0.22, seed=101)

    # TIER 1: MAJOR ARTERIES (2 prominent primary offshoots)
    t1_a = create_fracture_path((int(w * 0.42), -30), (w + 30, int(h * 0.40)), [
        (int(w * 0.48), int(h * 0.18)),
        (int(w * 0.68), int(h * 0.24)),
        (int(w * 0.86), int(h * 0.34)),
    ], depth=4, roughness=0.20, seed=202)

    t1_b = create_fracture_path(t0[int(len(t0) * 0.62)], (w + 30, int(h * 0.82)), [
        (int(w * 0.65), int(h * 0.70)),
        (int(w * 0.84), int(h * 0.76)),
    ], depth=4, roughness=0.19, seed=303)

    # TIER 2: MEDIUM FISSURES (Structural branches dividing plates)
    t2_a = create_fracture_path(t0[int(len(t0) * 0.28)], t1_a[int(len(t1_a) * 0.42)], [(int(w * 0.38), int(h * 0.26))], depth=3, roughness=0.22, seed=404)
    t2_b = create_fracture_path(t0[int(len(t0) * 0.52)], (-30, int(h * 0.74)), [(int(w * 0.16), int(h * 0.60))], depth=3, roughness=0.20, seed=505)
    t2_c = create_fracture_path(t1_a[int(len(t1_a) * 0.60)], (int(w * 0.85), -30), [(int(w * 0.80), int(h * 0.10))], depth=3, roughness=0.20, seed=606)
    t2_d = create_fracture_path(t0[int(len(t0) * 0.44)], t1_b[int(len(t1_b) * 0.32)], [(int(w * 0.52), int(h * 0.56))], depth=3, roughness=0.21, seed=707)

    # TIER 3: MINOR FRACTURES (Angular offshoots)
    t3_a = create_fracture_path((int(w * 0.12), -30), t0[int(len(t0) * 0.20)], [(int(w * 0.08), int(h * 0.08))], depth=3, roughness=0.22, seed=808)
    t3_b = create_fracture_path(t1_a[int(len(t1_a) * 0.30)], (int(w * 0.56), -30), [(int(w * 0.54), int(h * 0.06))], depth=2, roughness=0.24, seed=909)
    t3_c = create_fracture_path(t2_b[int(len(t2_b) * 0.50)], (int(w * 0.06), h + 30), [(int(w * 0.10), int(h * 0.82))], depth=2, roughness=0.22, seed=110)
    t3_d = create_fracture_path(t1_b[int(len(t1_b) * 0.55)], (int(w * 0.75), h + 30), [(int(w * 0.76), int(h * 0.88))], depth=2, roughness=0.20, seed=120)

    # TIER 4: MICRO-CRACKS (Crisp mineral breaks into stone plates)
    rng = random.Random(1337)
    t4_list = []
    for parent in [t0, t1_a, t1_b, t2_a, t2_b]:
        sub = generate_capillaries(parent, count=12, max_length=95, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        t4_list.extend(sub)

    # TIER 5: CAPILLARY HAIRLINES (Delicate spiderweb craquelure filaments)
    t5_list = []
    for parent in [t0, t1_a, t1_b, t2_a, t2_b, t2_c, t2_d]:
        threads = generate_capillaries(parent, count=24, max_length=150, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        t5_list.extend(threads)

    # Polygons with realistic jagged roughness
    # Tier 0 ribbon (20-28px)
    t0_shadow = generate_rough_ribbon_polygon(t0, lambda t, r: 26.0 + 8.0 * math.sin(t * math.pi * 3.0), offset_fn=lambda t, r: -2.5, seed=11)
    t0_foil = generate_rough_ribbon_polygon(t0, lambda t, r: 22.0 + 7.0 * math.sin(t * math.pi * 3.0), seed=22)
    t0_core = generate_rough_ribbon_polygon(t0, lambda t, r: 13.0 + 4.5 * math.sin(t * math.pi * 3.0), seed=33)
    t0_crest = generate_rough_ribbon_polygon(t0, lambda t, r: 3.5, offset_fn=lambda t, r: 1.2, seed=44)

    # Tier 1 ribbons (10-15px)
    t1_polys = []
    for i, tr in enumerate([t1_a, t1_b]):
        body = generate_rough_ribbon_polygon(tr, lambda t, r: 12.0 + 4.0 * math.sin(t * math.pi * 2.5), seed=55 + i)
        crest = generate_rough_ribbon_polygon(tr, lambda t, r: 2.5, offset_fn=lambda t, r: 0.8, seed=65 + i)
        t1_polys.append((body, crest, tr))

    # Tier 2 ribbons (5-8px)
    t2_polys = []
    for i, tr in enumerate([t2_a, t2_b, t2_c, t2_d]):
        body = generate_rough_ribbon_polygon(tr, lambda t, r: 6.5 + 2.0 * math.sin(t * math.pi * 2.0), seed=75 + i)
        crest = generate_rough_ribbon_polygon(tr, lambda t, r: 1.8, offset_fn=lambda t, r: 0.6, seed=85 + i)
        t2_polys.append((body, crest, tr))

    # Directional rim lights along fractures (illuminated polished stone edges)
    rim_paths = [t0, t1_a, t1_b, t2_a, t2_b]

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_advanced_svg_defs(w, h, theme="portoro")}

  <!-- 1. BASE STONE LAYER -->
  <rect width="{w}" height="{h}" fill="url(#portoroStoneBase)" filter="url(#portoroStoneNoise)" />

  <!-- 2. SECTOR LIGHTING (Authentic plate highlights & ambient depth) -->
  <g id="sector-lighting">
    <!-- Plate Sector A (Upper Left) -->
    <rect width="{w}" height="{h}" fill="url(#sectorLightA)" />
    <!-- Plate Sector B (Upper Right) -->
    <rect width="{w}" height="{h}" fill="url(#sectorLightB)" />
    <!-- Plate Sector C (Lower Left) -->
    <rect width="{w}" height="{h}" fill="url(#sectorLightC)" />
    <!-- Plate Sector D (Lower Right) -->
    <rect width="{w}" height="{h}" fill="url(#sectorLightD)" />
  </g>

  <!-- 3. STONE RIM EDGE LIGHTING (Polished rock rim reflecting light on the fracture lip) -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.45">
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#4a586d" stroke-width="2.2" transform="translate(1.5, -1.5)" />' for rp in rim_paths)}
  </g>

  <!-- 4. TIER 5: CAPILLARY HAIRLINES (0.5px - 0.8px Spiderweb Craquelure) -->
  <g id="tier-5-capillaries" fill="none" stroke="#dcb75e" opacity="0.38" stroke-width="0.75" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(cap)}" />' for cap in t5_list)}
  </g>

  <!-- 5. TIER 4: MICRO-CRACKS (1.2px - 1.8px Crisp Mineral Breaks) -->
  <g id="tier-4-microcracks" fill="none" stroke="#e8c35d" opacity="0.65" stroke-width="1.4" stroke-linecap="round" filter="url(#branchShadow)">
    {''.join(f'<path d="{points_to_d(mc)}" />' for mc in t4_list)}
  </g>

  <!-- 6. TIER 3: MINOR FRACTURES (2.5px - 4.2px Angular Offshoots) -->
  <g id="tier-3-minor" fill="none" stroke-linecap="round" filter="url(#branchShadow)">
    <path d="{points_to_d(t3_a)}" stroke="url(#goldDeepBase)" stroke-width="4.2" />
    <path d="{points_to_d(t3_a)}" stroke="url(#goldBodyShimmer)" stroke-width="2.8" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_a)}" stroke="url(#goldSpecularCrest)" stroke-width="1.1" />

    <path d="{points_to_d(t3_b)}" stroke="url(#goldDeepBase)" stroke-width="3.8" />
    <path d="{points_to_d(t3_b)}" stroke="url(#goldBodyShimmer)" stroke-width="2.4" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_b)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />

    <path d="{points_to_d(t3_c)}" stroke="url(#goldDeepBase)" stroke-width="3.6" />
    <path d="{points_to_d(t3_c)}" stroke="url(#goldBodyShimmer)" stroke-width="2.2" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_c)}" stroke="url(#goldSpecularCrest)" stroke-width="0.9" />

    <path d="{points_to_d(t3_d)}" stroke="url(#goldDeepBase)" stroke-width="3.5" />
    <path d="{points_to_d(t3_d)}" stroke="url(#goldBodyShimmer)" stroke-width="2.1" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_d)}" stroke="url(#goldSpecularCrest)" stroke-width="0.9" />
  </g>

  <!-- 7. TIER 2: MEDIUM FISSURES (5px - 8px Plate-Dividing Ribbons) -->
  <g id="tier-2-medium" filter="url(#branchShadow)">
    {''.join(f'''
    <path d="{body}" fill="url(#goldDeepBase)" />
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.9" />
    ''' for body, crest, _ in t2_polys)}
  </g>

  <!-- 8. TIER 1: MAJOR ARTERIES (10px - 15px Structural Ribbons) -->
  <g id="tier-1-major" filter="url(#branchShadow)">
    {''.join(f'''
    <path d="{body}" fill="url(#goldDeepBase)" />
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.95" />
    ''' for body, crest, _ in t1_polys)}
  </g>

  <!-- 9. TIER 0: MASTER SEAM (22px - 30px Primary Tectonic Fault Line) -->
  <g id="tier-0-master">
    <!-- Cast Crevice Shadow into Stone -->
    <path d="{t0_shadow}" fill="#020305" opacity="0.92" filter="url(#deepCreviceShadow)" />
    <!-- Eroded Outer Gold Foil Wash with Jagged Roughness -->
    <path d="{t0_foil}" fill="url(#goldDeepBase)" opacity="0.95" />
    <!-- Molten Solder Core with Dynamic Rock Roughness -->
    <path d="{t0_core}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- Sunlit Specular Apex Crest -->
    <path d="{t0_crest}" fill="url(#goldSpecularCrest)" opacity="0.98" />
  </g>
</svg>"""
    return svg


# ==============================================================================
# 2. GENERATOR: DUAL SPLIT MARBLE WITH 6-TIER CRACK HIERARCHY & SECTOR LIGHTING
# ==============================================================================
def build_hierarchical_split(w=1440, h=900):
    """Updates widescreen Dual Split Marble with 6-tier crack hierarchy and sector lighting."""
    # TIER 0: CENTRAL TECTONIC SEAM
    start = (int(w * 0.58), -30)
    end = (int(w * 0.38), h + 30)
    controls = [
        (int(w * 0.54), int(h * 0.22)),
        (int(w * 0.49), int(h * 0.44)),
        (int(w * 0.46), int(h * 0.65)),
        (int(w * 0.42), int(h * 0.82)),
    ]
    t0 = create_fracture_path(start, end, controls, depth=5, roughness=0.20, seed=2026)

    left_poly_pts = [(-50, -50)] + t0 + [(-50, h + 50)]
    right_poly_pts = [(w + 50, -50)] + t0 + [(w + 50, h + 50)]

    left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly_pts) + " Z"
    right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly_pts) + " Z"

    # TIER 1: MAJOR TRIBUTARIES (cutting into obsidian left and Carrara right)
    t1_left = create_fracture_path(t0[int(len(t0) * 0.20)], (int(w * 0.16), int(h * 0.12)), [(int(w * 0.34), int(h * 0.14))], depth=4, roughness=0.22, seed=101)
    t1_right = create_fracture_path(t0[int(len(t0) * 0.28)], (int(w * 0.84), int(h * 0.22)), [(int(w * 0.68), int(h * 0.25))], depth=4, roughness=0.19, seed=201)

    # TIER 2: MEDIUM FISSURES
    t2_left1 = create_fracture_path(t0[int(len(t0) * 0.48)], (int(w * 0.08), int(h * 0.52)), [(int(w * 0.26), int(h * 0.46))], depth=3, roughness=0.22, seed=301)
    t2_left2 = create_fracture_path(t0[int(len(t0) * 0.74)], (int(w * 0.06), int(h * 0.86)), [(int(w * 0.20), int(h * 0.78))], depth=3, roughness=0.20, seed=401)
    t2_right1 = create_fracture_path(t0[int(len(t0) * 0.62)], (int(w * 0.90), int(h * 0.74)), [(int(w * 0.66), int(h * 0.68))], depth=3, roughness=0.20, seed=501)

    # TIER 3: MINOR FRACTURES
    t3_a = create_fracture_path(t1_left[int(len(t1_left) * 0.50)], (int(w * 0.10), int(h * 0.24)), [], depth=2, roughness=0.22, seed=601)
    t3_b = create_fracture_path(t1_left[int(len(t1_left) * 0.75)], (int(w * 0.04), int(h * 0.08)), [], depth=2, roughness=0.22, seed=602)
    t3_c = create_fracture_path(t2_left1[int(len(t2_left1) * 0.60)], (int(w * 0.04), int(h * 0.65)), [], depth=2, roughness=0.22, seed=603)
    t3_d = create_fracture_path(t1_right[int(len(t1_right) * 0.55)], (int(w * 0.94), int(h * 0.15)), [], depth=2, roughness=0.20, seed=604)

    # TIER 4: MICRO-CRACKS
    rng = random.Random(2026)
    t4_list = []
    for parent in [t0, t1_left, t1_right, t2_left1, t2_right1]:
        sub = generate_capillaries(parent, count=10, max_length=90, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        t4_list.extend(sub)

    # TIER 5: CAPILLARY HAIRLINES
    t5_list = []
    for parent in [t0, t1_left, t1_right, t2_left1, t2_left2, t2_right1]:
        threads = generate_capillaries(parent, count=20, max_length=140, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        t5_list.extend(threads)

    # Polygons
    t0_shadow = generate_rough_ribbon_polygon(t0, lambda t, r: 26.0 + 8.0 * math.sin(t * math.pi * 3.5), offset_fn=lambda t, r: -2.5, seed=12)
    t0_foil = generate_rough_ribbon_polygon(t0, lambda t, r: 22.0 + 7.0 * math.sin(t * math.pi * 3.5), seed=23)
    t0_core = generate_rough_ribbon_polygon(t0, lambda t, r: 13.0 + 4.5 * math.sin(t * math.pi * 3.5), seed=34)
    t0_crest = generate_rough_ribbon_polygon(t0, lambda t, r: 3.5, offset_fn=lambda t, r: 1.2, seed=56)

    t1_left_body = generate_rough_ribbon_polygon(t1_left, lambda t, r: 12.0 + 3.5 * math.sin(t * math.pi * 2.0), seed=71)
    t1_left_crest = generate_rough_ribbon_polygon(t1_left, lambda t, r: 2.5, offset_fn=lambda t, r: 0.8, seed=72)

    t1_right_body = generate_rough_ribbon_polygon(t1_right, lambda t, r: 11.0 + 3.0 * math.sin(t * math.pi * 2.0), seed=73)
    t1_right_crest = generate_rough_ribbon_polygon(t1_right, lambda t, r: 2.2, offset_fn=lambda t, r: 0.8, seed=74)

    t2_left1_body = generate_rough_ribbon_polygon(t2_left1, lambda t, r: 7.0, seed=81)
    t2_left1_crest = generate_rough_ribbon_polygon(t2_left1, lambda t, r: 1.8, offset_fn=lambda t, r: 0.6, seed=82)

    t2_left2_body = generate_rough_ribbon_polygon(t2_left2, lambda t, r: 6.5, seed=83)
    t2_left2_crest = generate_rough_ribbon_polygon(t2_left2, lambda t, r: 1.6, offset_fn=lambda t, r: 0.6, seed=84)

    t2_right1_body = generate_rough_ribbon_polygon(t2_right1, lambda t, r: 6.5, seed=85)
    t2_right1_crest = generate_rough_ribbon_polygon(t2_right1, lambda t, r: 1.6, offset_fn=lambda t, r: 0.6, seed=86)

    # Smoky quartz veins on Carrara right
    vein_q1 = create_fracture_path((int(w * 0.65), -20), (int(w * 0.95), int(h * 0.65)), [(int(w * 0.82), int(h * 0.3))], depth=3, roughness=0.14, seed=701)
    vein_q2 = create_fracture_path((int(w * 0.55), int(h * 0.45)), (int(w * 0.85), int(h * 0.95)), [(int(w * 0.72), int(h * 0.7))], depth=3, roughness=0.16, seed=702)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_advanced_svg_defs(w, h, theme="split")}

  <clipPath id="leftDesktopClip">
    <path d="{left_d}" />
  </clipPath>
  <clipPath id="rightDesktopClip">
    <path d="{right_d}" />
  </clipPath>

  <!-- 1. BASE STONE SLABS -->
  <g id="marble-base-slabs">
    <!-- Obsidian Black Left (Retail) -->
    <g clip-path="url(#leftDesktopClip)">
      <rect width="{w}" height="{h}" fill="url(#portoroStoneBase)" filter="url(#portoroStoneNoise)" />
      <!-- Sector Lighting on Left Plate -->
      <rect width="{w}" height="{h}" fill="url(#sectorLightA)" />
      <rect width="{w}" height="{h}" fill="url(#sectorLightC)" />
    </g>
    <!-- Carrara White Right (Wholesale) -->
    <g clip-path="url(#rightDesktopClip)">
      <rect width="{w}" height="{h}" fill="url(#carraraStoneBase)" filter="url(#carraraStoneNoise)" />
      <!-- Smoky Quartz Veins -->
      <g opacity="0.32" stroke="#7e8a9c" fill="none" stroke-linecap="round">
        <path d="{points_to_d(vein_q1)}" stroke-width="14" opacity="0.22" filter="blur(8px)" />
        <path d="{points_to_d(vein_q1)}" stroke-width="4.2" filter="blur(2px)" />
        <path d="{points_to_d(vein_q2)}" stroke-width="10" opacity="0.18" filter="blur(6px)" />
        <path d="{points_to_d(vein_q2)}" stroke-width="3.0" />
      </g>
    </g>
  </g>

  <!-- 2. STONE RIM EDGE LIGHTING -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="0.45">
    <path d="{points_to_d(t0)}" stroke="#4a586d" stroke-width="2.2" transform="translate(1.5, -1.5)" />
    <path d="{points_to_d(t1_left)}" stroke="#4a586d" stroke-width="1.8" transform="translate(1.2, -1.2)" />
  </g>

  <!-- 3. TIER 5: CAPILLARY HAIRLINES (0.5px - 0.8px) -->
  <g id="tier-5-capillaries" fill="none" stroke="#dcb75e" opacity="0.40" stroke-width="0.75" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(cap)}" />' for cap in t5_list)}
  </g>

  <!-- 4. TIER 4: MICRO-CRACKS (1.2px - 1.8px) -->
  <g id="tier-4-microcracks" fill="none" stroke="#e8c35d" opacity="0.65" stroke-width="1.4" stroke-linecap="round" filter="url(#branchShadow)">
    {''.join(f'<path d="{points_to_d(mc)}" />' for mc in t4_list)}
  </g>

  <!-- 5. TIER 3: MINOR FRACTURES (2.5px - 4.2px) -->
  <g id="tier-3-minor" fill="none" stroke-linecap="round" filter="url(#branchShadow)">
    <path d="{points_to_d(t3_a)}" stroke="url(#goldDeepBase)" stroke-width="3.8" />
    <path d="{points_to_d(t3_a)}" stroke="url(#goldBodyShimmer)" stroke-width="2.5" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_a)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />

    <path d="{points_to_d(t3_b)}" stroke="url(#goldDeepBase)" stroke-width="3.4" />
    <path d="{points_to_d(t3_b)}" stroke="url(#goldBodyShimmer)" stroke-width="2.2" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_b)}" stroke="url(#goldSpecularCrest)" stroke-width="0.9" />

    <path d="{points_to_d(t3_c)}" stroke="url(#goldDeepBase)" stroke-width="3.2" />
    <path d="{points_to_d(t3_c)}" stroke="url(#goldBodyShimmer)" stroke-width="2.0" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_c)}" stroke="url(#goldSpecularCrest)" stroke-width="0.8" />

    <path d="{points_to_d(t3_d)}" stroke="url(#goldDeepBase)" stroke-width="3.2" />
    <path d="{points_to_d(t3_d)}" stroke="url(#goldBodyShimmer)" stroke-width="2.0" filter="url(#rockRoughnessFilter)" />
    <path d="{points_to_d(t3_d)}" stroke="url(#goldSpecularCrest)" stroke-width="0.8" />
  </g>

  <!-- 6. TIER 2: MEDIUM FISSURES (5px - 8px) -->
  <g id="tier-2-medium" filter="url(#branchShadow)">
    <path d="{t2_left1_body}" fill="url(#goldDeepBase)" />
    <path d="{t2_left1_body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{t2_left1_crest}" fill="url(#goldSpecularCrest)" opacity="0.9" />

    <path d="{t2_left2_body}" fill="url(#goldDeepBase)" />
    <path d="{t2_left2_body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{t2_left2_crest}" fill="url(#goldSpecularCrest)" opacity="0.9" />

    <path d="{t2_right1_body}" fill="url(#goldDeepBase)" />
    <path d="{t2_right1_body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{t2_right1_crest}" fill="url(#goldSpecularCrest)" opacity="0.9" />
  </g>

  <!-- 7. TIER 1: MAJOR ARTERIES (10px - 15px) -->
  <g id="tier-1-major" filter="url(#branchShadow)">
    <path d="{t1_left_body}" fill="url(#goldDeepBase)" />
    <path d="{t1_left_body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{t1_left_crest}" fill="url(#goldSpecularCrest)" opacity="0.95" />

    <path d="{t1_right_body}" fill="url(#goldDeepBase)" />
    <path d="{t1_right_body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{t1_right_crest}" fill="url(#goldSpecularCrest)" opacity="0.95" />
  </g>

  <!-- 8. TIER 0: MASTER CENTRAL SEAM (22px - 30px) -->
  <g id="tier-0-master">
    <path d="{t0_shadow}" fill="#020305" opacity="0.92" filter="url(#deepCreviceShadow)" />
    <path d="{t0_foil}" fill="url(#goldDeepBase)" opacity="0.95" />
    <path d="{t0_core}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <path d="{t0_crest}" fill="url(#goldSpecularCrest)" opacity="0.98" />
  </g>
</svg>"""
    return svg


def main():
    print("Generating enhanced backgrounds with 6-tier crack hierarchy, realistic roughness, and sector lighting...")

    # 1. Black Portoro Gold
    portoro_svg = build_hierarchical_portoro()
    p_portoro = ASSETS_DIR / "bg-black-portoro-gold.svg"
    p_portoro.write_text(portoro_svg, encoding="utf-8")
    (PENPOT_ASSETS / "bg-black-portoro-gold.svg").write_text(portoro_svg, encoding="utf-8")
    print(f"Saved {p_portoro}")

    # 2. Dual Split Marble
    split_svg = build_hierarchical_split()
    p_split = ASSETS_DIR / "kintsugi-split-marble-full.svg"
    p_split.write_text(split_svg, encoding="utf-8")
    (PENPOT_ASSETS / "kintsugi-split-marble-full.svg").write_text(split_svg, encoding="utf-8")
    print(f"Saved {p_split}")

    # Render PNGs with Playwright
    print("Rendering high-res PNG previews via Chromium Playwright...")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})

        page.goto(p_portoro.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "bg-black-portoro-gold.png"))
        print("Rendered bg-black-portoro-gold.png")

        page.goto(p_split.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "kintsugi-split-marble-full.png"))
        print("Rendered kintsugi-split-marble-full.png")

        browser.close()

    print("Generation and rendering complete!")


if __name__ == "__main__":
    main()
