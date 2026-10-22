"""Procedural generator for Authentic Dual Split Kintsugi Marble (Black Nero Marquina & White Carrara).
Replicates reference image: split-black-white-gold-kintsugi.jpg
Fixes:
- Uses userSpaceOnUse clipping masks to prevent any filter bounding-box seams or clipping.
- Generates organic marble clouds using layered displacement and soft quartz strokes.
- Produces organic, jagged gold foil seams with authentic micro-fractures and granular specular sparkle.
- Outputs desktop canvas, portrait canvas, and 3 component card variations (retail, wholesale, split).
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


def create_fracture_path(start, end, control_points, depth=4, roughness=0.20, seed=42):
    """Generates jagged, brittle fractal cleavage line between two points."""
    rng = random.Random(seed)
    points = [start] + control_points + [end]

    for d in range(depth):
        new_pts = [points[0]]
        cur_rough = roughness / (1.30 ** d)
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
    """Generates variable-width molten gold ribbon along fracture points."""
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
    """Generates delicate spiderweb micro-fissures radiating from fracture."""
    rng = random.Random(seed)
    lines = []
    n = len(source_pts)

    for _ in range(count):
        idx = rng.randint(4, n - 5)
        sx, sy = source_pts[idx]

        base_angle = math.pi if spread_dir < 0 else 0.0
        angle = base_angle + rng.uniform(-1.0, 1.0)
        cur_len = rng.uniform(20, max_length)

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


def get_svg_defs(w, h):
    return f"""
  <defs>
    <!-- Stone Marbling Noise Filter defined in userSpaceOnUse to avoid any bounding box clipping -->
    <filter id="darkMarbleFilter" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.007 0.010" numOctaves="5" seed="111" result="noise" />
      <feColorMatrix type="matrix" values="
        0.22 0 0 0 0.06
        0 0.24 0 0 0.07
        0 0 0.28 0 0.09
        0 0 0 0.90 0" in="noise" result="cloud" />
      <feBlend mode="screen" in="SourceGraphic" in2="cloud" />
    </filter>

    <filter id="whiteMarbleFilter" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.005 0.008" numOctaves="4" seed="222" result="smoke" />
      <feColorMatrix type="matrix" values="
        0.55 0 0 0 0.55
        0 0.58 0 0 0.58
        0 0 0.62 0 0.62
        0 0 0 0.75 0" in="smoke" result="quartz" />
      <feBlend mode="multiply" in="SourceGraphic" in2="quartz" />
    </filter>

    <!-- Gold Leaf Sparkle strictly clipped to SourceAlpha -->
    <filter id="goldSparkleFilter" x="-20%" y="-20%" width="140%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.16 0.16" numOctaves="3" seed="333" result="granule" />
      <feSpecularLighting in="granule" surfaceScale="2.2" specularConstant="1.6" specularExponent="24" lighting-color="#fffde0" result="specLight">
        <fePointLight x="{w * 0.5}" y="{h * 0.3}" z="180" />
      </feSpecularLighting>
      <feComposite in="specLight" in2="SourceAlpha" operator="in" result="clippedSpec" />
      <feComposite in="SourceGraphic" in2="clippedSpec" operator="arithmetic" k1="0" k2="1.0" k3="0.85" k4="0" />
    </filter>

    <!-- Soft 3D fracture shadow -->
    <filter id="fractureShadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="-2" dy="2" stdDeviation="3.5" flood-color="#020305" flood-opacity="0.85" />
    </filter>

    <filter id="branchShadow" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="-1.5" dy="1.5" stdDeviation="2" flood-color="#000000" flood-opacity="0.75" />
    </filter>

    <!-- Gradients -->
    <linearGradient id="goldDeepBase" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#5c3809" />
      <stop offset="35%" stop-color="#825615" />
      <stop offset="70%" stop-color="#a47726" />
      <stop offset="100%" stop-color="#503006" />
    </linearGradient>

    <linearGradient id="goldBodyShimmer" x1="0%" y1="0%" x2="100%" y2="80%">
      <stop offset="0%" stop-color="#c99f3b" />
      <stop offset="25%" stop-color="#ebb94a" />
      <stop offset="50%" stop-color="#ffd566" />
      <stop offset="75%" stop-color="#dfa837" />
      <stop offset="100%" stop-color="#b88320" />
    </linearGradient>

    <linearGradient id="goldFoilErosion" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#a27e32" />
      <stop offset="40%" stop-color="#d4aa48" />
      <stop offset="75%" stop-color="#f0cb67" />
      <stop offset="100%" stop-color="#8b6520" />
    </linearGradient>

    <linearGradient id="goldSpecularCrest" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fffce8" />
      <stop offset="40%" stop-color="#ffffff" />
      <stop offset="75%" stop-color="#fff4c2" />
      <stop offset="100%" stop-color="#f6d371" />
    </linearGradient>

    <linearGradient id="darkStoneGradient" x1="0%" y1="0%" x2="80%" y2="100%">
      <stop offset="0%" stop-color="#0b0e13" />
      <stop offset="30%" stop-color="#141820" />
      <stop offset="65%" stop-color="#1f2530" />
      <stop offset="100%" stop-color="#101318" />
    </linearGradient>

    <linearGradient id="whiteStoneGradient" x1="10%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#fcfcfd" />
      <stop offset="35%" stop-color="#f3f5f8" />
      <stop offset="70%" stop-color="#e3e7ee" />
      <stop offset="100%" stop-color="#d6dce6" />
    </linearGradient>
  </defs>
"""


# ==============================================================================
# BUILDER: PORTRAIT SPLIT MARBLE (800x1200) - 1:1 match to user photo
# ==============================================================================
def build_portrait_texture(w=800, h=1200):
    start = (int(w * 0.70), -30)
    end = (int(w * 0.18), h + 30)
    controls = [
        (int(w * 0.65), int(h * 0.15)),
        (int(w * 0.53), int(h * 0.38)),
        (int(w * 0.44), int(h * 0.58)),
        (int(w * 0.32), int(h * 0.82)),
    ]
    main_pts = create_fracture_path(start, end, controls, depth=4, roughness=0.18, seed=808)

    left_poly_pts = [(-50, -50)] + main_pts + [(-50, h + 50)]
    right_poly_pts = [(w + 50, -50)] + main_pts + [(w + 50, h + 50)]

    left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly_pts) + " Z"
    right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly_pts) + " Z"

    def foil_w(t, rng):
        base = 24.0 + 10.0 * math.sin(t * math.pi * 3.0)
        return max(12.0, base + rng.uniform(-5.0, 8.0))

    def core_w(t, rng):
        base = 14.0 + 6.0 * math.sin(t * math.pi * 3.0)
        return max(6.5, base + rng.uniform(-2.5, 4.0))

    def crest_w(t, rng):
        return max(2.2, core_w(t, rng) * 0.38)

    seam_foil_poly = generate_ribbon_polygon(main_pts, foil_w, seed=23)
    seam_core_poly = generate_ribbon_polygon(main_pts, core_w, seed=34)
    seam_crest_poly = generate_ribbon_polygon(main_pts, crest_w, offset_fn=lambda t, r: 1.5, seed=56)

    # Tributaries - accurately matching photo
    # Branch 1: Upper-left crack cutting into black stone
    b1_start = main_pts[int(len(main_pts) * 0.18)]
    b1_pts = create_fracture_path(b1_start, (int(w * 0.15), int(h * 0.10)), [(int(w * 0.42), int(h * 0.12))], depth=3, roughness=0.22, seed=901)
    b1_sub1 = create_fracture_path(b1_pts[int(len(b1_pts) * 0.45)], (int(w * 0.10), int(h * 0.22)), [], depth=2, roughness=0.24, seed=902)
    b1_sub2 = create_fracture_path(b1_pts[int(len(b1_pts) * 0.70)], (int(w * 0.04), int(h * 0.08)), [], depth=2, roughness=0.22, seed=903)

    # Branch 2: Mid-left diagonal fracture
    b2_start = main_pts[int(len(main_pts) * 0.46)]
    b2_pts = create_fracture_path(b2_start, (int(w * 0.06), int(h * 0.52)), [(int(w * 0.26), int(h * 0.48))], depth=3, roughness=0.20, seed=904)

    # Branch 3: Lower-left fracture
    b3_start = main_pts[int(len(main_pts) * 0.74)]
    b3_pts = create_fracture_path(b3_start, (int(w * 0.05), int(h * 0.90)), [(int(w * 0.18), int(h * 0.82))], depth=3, roughness=0.19, seed=905)

    # White slab tributaries
    b4_start = main_pts[int(len(main_pts) * 0.28)]
    b4_pts = create_fracture_path(b4_start, (int(w * 0.90), int(h * 0.28)), [(int(w * 0.76), int(h * 0.30))], depth=3, roughness=0.18, seed=906)

    b5_start = main_pts[int(len(main_pts) * 0.62)]
    b5_pts = create_fracture_path(b5_start, (int(w * 0.92), int(h * 0.78)), [(int(w * 0.70), int(h * 0.70))], depth=3, roughness=0.19, seed=907)

    # Craquelure capillaries
    craquelure_dark = generate_craquelure_threads(main_pts, count=90, max_length=160, spread_dir=-1, w_bounds=w, h_bounds=h, seed=920)
    craquelure_white = generate_craquelure_threads(main_pts, count=75, max_length=140, spread_dir=1, w_bounds=w, h_bounds=h, seed=921)

    # Quartz soft clouds on white marble
    vein_q1 = create_fracture_path((int(w * 0.62), -20), (int(w * 0.96), int(h * 0.60)), [(int(w * 0.82), int(h * 0.25))], depth=3, roughness=0.12, seed=931)
    vein_q2 = create_fracture_path((int(w * 0.50), int(h * 0.45)), (int(w * 0.85), int(h * 0.98)), [(int(w * 0.72), int(h * 0.72))], depth=3, roughness=0.14, seed=932)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_svg_defs(w, h)}

  <clipPath id="leftSlabClip">
    <path d="{left_d}" />
  </clipPath>
  <clipPath id="rightSlabClip">
    <path d="{right_d}" />
  </clipPath>

  <!-- BASE SLABS USING CLIPPED FULL RECTANGLES TO ELIMINATE BOUNDING BOX FILTER ARTIFACTS -->
  <g id="marble-base-slabs">
    <!-- Dark Marble Slab (Left) -->
    <g clip-path="url(#leftSlabClip)">
      <rect width="{w}" height="{h}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleFilter)" />
    </g>
    
    <!-- White Marble Slab (Right) -->
    <g clip-path="url(#rightSlabClip)">
      <rect width="{w}" height="{h}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleFilter)" />
      <!-- Smoky Quartz Veining on White Marble -->
      <g opacity="0.32" stroke="#7e8a9c" fill="none" stroke-linecap="round">
        <path d="{points_to_d(vein_q1)}" stroke-width="14" opacity="0.22" />
        <path d="{points_to_d(vein_q1)}" stroke-width="4.5" />
        <path d="{points_to_d(vein_q2)}" stroke-width="10" opacity="0.18" />
        <path d="{points_to_d(vein_q2)}" stroke-width="3.2" />
      </g>
    </g>
  </g>

  <!-- DELICATE CRAQUELURE SPIDERWEB CAPILLARIES -->
  <g id="craquelure-capillaries" fill="none" stroke-linecap="round">
    <g stroke="#d5b058" opacity="0.42" stroke-width="0.85">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_dark)}
    </g>
    <g stroke="#b89342" opacity="0.48" stroke-width="0.75">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_white)}
    </g>
  </g>

  <!-- SECONDARY BRANCH VEINS (Tributaries) -->
  <g id="branch-veins" fill="none" stroke-linecap="round" filter="url(#branchShadow)">
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldDeepBase)" stroke-width="8.0" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="4.8" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.8" />
    <path d="{points_to_d(b1_sub1)}" stroke="url(#goldBodyShimmer)" stroke-width="3.0" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b1_sub1)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />
    <path d="{points_to_d(b1_sub2)}" stroke="url(#goldBodyShimmer)" stroke-width="2.4" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b1_sub2)}" stroke="url(#goldSpecularCrest)" stroke-width="0.8" />

    <path d="{points_to_d(b2_pts)}" stroke="url(#goldDeepBase)" stroke-width="6.8" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="4.0" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.4" />

    <path d="{points_to_d(b3_pts)}" stroke="url(#goldDeepBase)" stroke-width="6.2" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.6" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.3" />

    <path d="{points_to_d(b4_pts)}" stroke="url(#goldDeepBase)" stroke-width="5.5" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.4" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.2" />

    <path d="{points_to_d(b5_pts)}" stroke="url(#goldDeepBase)" stroke-width="4.8" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="2.8" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />
  </g>

  <!-- CENTRAL KINTSUGI SEAM (3D Multi-Layer Gold Foil & Solder) -->
  <g id="kintsugi-main-seam" filter="url(#fractureShadow)">
    <!-- Outer Eroded Gold Foil Border -->
    <path d="{seam_foil_poly}" fill="url(#goldFoilErosion)" opacity="0.92" />
    <!-- Molten Solder Core Foundation -->
    <path d="{seam_core_poly}" fill="url(#goldDeepBase)" />
    <!-- Granular Shimmering Gold Leaf with Specular Light -->
    <path d="{seam_core_poly}" fill="url(#goldBodyShimmer)" filter="url(#goldSparkleFilter)" />
    <!-- Sunlit Specular Ridge Crest -->
    <path d="{seam_crest_poly}" fill="url(#goldSpecularCrest)" opacity="0.95" />
  </g>
</svg>"""
    return svg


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

    left_poly_pts = [(-50, -50)] + main_pts + [(-50, h + 50)]
    right_poly_pts = [(w + 50, -50)] + main_pts + [(w + 50, h + 50)]

    left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly_pts) + " Z"
    right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly_pts) + " Z"

    def foil_w(t, rng):
        base = 24.0 + 9.0 * math.sin(t * math.pi * 3.5)
        return max(12.0, base + rng.uniform(-4.0, 7.0))

    def core_w(t, rng):
        base = 14.0 + 5.5 * math.sin(t * math.pi * 3.5)
        return max(6.5, base + rng.uniform(-2.5, 3.5))

    def crest_w(t, rng):
        return max(2.2, core_w(t, rng) * 0.38)

    seam_foil_poly = generate_ribbon_polygon(main_pts, foil_w, seed=23)
    seam_core_poly = generate_ribbon_polygon(main_pts, core_w, seed=34)
    seam_crest_poly = generate_ribbon_polygon(main_pts, crest_w, offset_fn=lambda t, r: 1.4, seed=56)

    # Tributaries
    b1_start = main_pts[int(len(main_pts) * 0.20)]
    b1_pts = create_fracture_path(b1_start, (int(w * 0.18), int(h * 0.14)), [(int(w * 0.35), int(h * 0.16))], depth=3, roughness=0.20, seed=101)
    b1_sub = create_fracture_path(b1_pts[int(len(b1_pts) * 0.55)], (int(w * 0.12), int(h * 0.26)), [], depth=2, roughness=0.22, seed=102)

    b2_start = main_pts[int(len(main_pts) * 0.48)]
    b2_pts = create_fracture_path(b2_start, (int(w * 0.10), int(h * 0.52)), [(int(w * 0.28), int(h * 0.46))], depth=3, roughness=0.22, seed=201)

    b3_start = main_pts[int(len(main_pts) * 0.75)]
    b3_pts = create_fracture_path(b3_start, (int(w * 0.08), int(h * 0.85)), [(int(w * 0.22), int(h * 0.76))], depth=3, roughness=0.20, seed=301)

    b4_start = main_pts[int(len(main_pts) * 0.28)]
    b4_pts = create_fracture_path(b4_start, (int(w * 0.82), int(h * 0.22)), [(int(w * 0.68), int(h * 0.26))], depth=3, roughness=0.18, seed=401)

    b5_start = main_pts[int(len(main_pts) * 0.62)]
    b5_pts = create_fracture_path(b5_start, (int(w * 0.88), int(h * 0.72)), [(int(w * 0.64), int(h * 0.66))], depth=3, roughness=0.20, seed=501)

    craquelure_dark = generate_craquelure_threads(main_pts, count=75, max_length=135, spread_dir=-1, w_bounds=w, h_bounds=h, seed=601)
    craquelure_white = generate_craquelure_threads(main_pts, count=60, max_length=115, spread_dir=1, w_bounds=w, h_bounds=h, seed=602)

    vein_q1 = create_fracture_path((int(w * 0.65), -20), (int(w * 0.95), int(h * 0.65)), [(int(w * 0.82), int(h * 0.3))], depth=3, roughness=0.14, seed=701)
    vein_q2 = create_fracture_path((int(w * 0.55), int(h * 0.45)), (int(w * 0.85), int(h * 0.95)), [(int(w * 0.72), int(h * 0.7))], depth=3, roughness=0.16, seed=702)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_svg_defs(w, h)}

  <clipPath id="leftDesktopClip">
    <path d="{left_d}" />
  </clipPath>
  <clipPath id="rightDesktopClip">
    <path d="{right_d}" />
  </clipPath>

  <g id="marble-base-slabs">
    <g clip-path="url(#leftDesktopClip)">
      <rect width="{w}" height="{h}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleFilter)" />
    </g>
    <g clip-path="url(#rightDesktopClip)">
      <rect width="{w}" height="{h}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleFilter)" />
      <g opacity="0.30" stroke="#7e8a9c" fill="none" stroke-linecap="round">
        <path d="{points_to_d(vein_q1)}" stroke-width="12" opacity="0.22" />
        <path d="{points_to_d(vein_q1)}" stroke-width="3.8" />
        <path d="{points_to_d(vein_q2)}" stroke-width="9" opacity="0.18" />
        <path d="{points_to_d(vein_q2)}" stroke-width="2.8" />
      </g>
    </g>
  </g>

  <g id="craquelure-capillaries" fill="none" stroke-linecap="round">
    <g stroke="#d5b058" opacity="0.40" stroke-width="0.80">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_dark)}
    </g>
    <g stroke="#b89342" opacity="0.45" stroke-width="0.75">
      {''.join(f'<path d="{points_to_d(pts)}" />' for pts in craquelure_white)}
    </g>
  </g>

  <g id="branch-veins" fill="none" stroke-linecap="round" filter="url(#branchShadow)">
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldDeepBase)" stroke-width="7.5" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="4.5" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b1_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.6" />
    <path d="{points_to_d(b1_sub)}" stroke="url(#goldBodyShimmer)" stroke-width="2.5" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b1_sub)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />

    <path d="{points_to_d(b2_pts)}" stroke="url(#goldDeepBase)" stroke-width="6.5" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.8" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b2_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.4" />

    <path d="{points_to_d(b3_pts)}" stroke="url(#goldDeepBase)" stroke-width="6.0" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.5" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b3_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.2" />

    <path d="{points_to_d(b4_pts)}" stroke="url(#goldDeepBase)" stroke-width="5.5" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="3.2" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b4_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.2" />

    <path d="{points_to_d(b5_pts)}" stroke="url(#goldDeepBase)" stroke-width="4.8" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldBodyShimmer)" stroke-width="2.8" filter="url(#goldSparkleFilter)" />
    <path d="{points_to_d(b5_pts)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />
  </g>

  <g id="kintsugi-main-seam" filter="url(#fractureShadow)">
    <path d="{seam_foil_poly}" fill="url(#goldFoilErosion)" opacity="0.92" />
    <path d="{seam_core_poly}" fill="url(#goldDeepBase)" />
    <path d="{seam_core_poly}" fill="url(#goldBodyShimmer)" filter="url(#goldSparkleFilter)" />
    <path d="{seam_crest_poly}" fill="url(#goldSpecularCrest)" opacity="0.95" />
  </g>
</svg>"""
    return svg


# ==============================================================================
# BUILDER: COMPONENT PRODUCT CARDS (380x560)
# ==============================================================================
def build_card_svg(variant="split", w=380, h=560):
    rx = 24

    if variant == "split":
        start = (int(w * 0.65), -20)
        end = (int(w * 0.35), h + 20)
        controls = [(int(w * 0.58), int(h * 0.35)), (int(w * 0.45), int(h * 0.68))]
        main_pts = create_fracture_path(start, end, controls, depth=3, roughness=0.18, seed=44)

        left_poly = [(-20, -20)] + main_pts + [(-20, h + 20)]
        right_poly = [(w + 20, -20)] + main_pts + [(w + 20, h + 20)]

        left_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in left_poly) + " Z"
        right_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in right_poly) + " Z"

        seam_foil = generate_ribbon_polygon(main_pts, lambda t, r: 14.0, seed=23)
        seam_core = generate_ribbon_polygon(main_pts, lambda t, r: 8.5, seed=34)
        seam_crest = generate_ribbon_polygon(main_pts, lambda t, r: 3.0, offset_fn=lambda t, r: 1.0, seed=56)

        stone_content = f"""
    <clipPath id="cardLeftClip">
      <path d="{left_d}" />
    </clipPath>
    <clipPath id="cardRightClip">
      <path d="{right_d}" />
    </clipPath>

    <g clip-path="url(#cardLeftClip)">
      <rect width="{w}" height="{h}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleFilter)" />
    </g>
    <g clip-path="url(#cardRightClip)">
      <rect width="{w}" height="{h}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleFilter)" />
    </g>
    <g id="card-seam" filter="url(#fractureShadow)">
      <path d="{seam_foil}" fill="url(#goldFoilErosion)" opacity="0.9" />
      <path d="{seam_core}" fill="url(#goldDeepBase)" />
      <path d="{seam_core}" fill="url(#goldBodyShimmer)" filter="url(#goldSparkleFilter)" />
      <path d="{seam_crest}" fill="url(#goldSpecularCrest)" />
    </g>
"""
        card_stroke = "url(#goldBodyShimmer)"
        title_color = "#ffffff"
        sku_color = "#e2c068"
        price_color = "#ffffff"

    elif variant == "retail":
        c_start = (int(w * 0.95), -10)
        c_end = (w + 10, int(h * 0.32))
        c_pts = create_fracture_path(c_start, c_end, [(int(w * 0.88), int(h * 0.16))], depth=3, roughness=0.20, seed=55)
        seam_core = generate_ribbon_polygon(c_pts, lambda t, r: 8.0, seed=77)
        seam_crest = generate_ribbon_polygon(c_pts, lambda t, r: 2.8, offset_fn=lambda t, r: 1.0, seed=88)

        stone_content = f"""
    <rect width="{w}" height="{h}" fill="url(#darkStoneGradient)" filter="url(#darkMarbleFilter)" />
    <g id="card-corner-vein" filter="url(#branchShadow)">
      <path d="{seam_core}" fill="url(#goldDeepBase)" />
      <path d="{seam_core}" fill="url(#goldBodyShimmer)" filter="url(#goldSparkleFilter)" />
      <path d="{seam_crest}" fill="url(#goldSpecularCrest)" />
    </g>
"""
        card_stroke = "rgba(218, 175, 78, 0.5)"
        title_color = "#ffffff"
        sku_color = "#e2c068"
        price_color = "#ffffff"

    else:  # wholesale
        c_start = (-10, int(h * 0.18))
        c_end = (int(w * 0.35), -10)
        c_pts = create_fracture_path(c_start, c_end, [(int(w * 0.12), int(h * 0.08))], depth=3, roughness=0.20, seed=66)
        seam_core = generate_ribbon_polygon(c_pts, lambda t, r: 7.5, seed=78)
        seam_crest = generate_ribbon_polygon(c_pts, lambda t, r: 2.5, offset_fn=lambda t, r: 1.0, seed=89)

        stone_content = f"""
    <rect width="{w}" height="{h}" fill="url(#whiteStoneGradient)" filter="url(#whiteMarbleFilter)" />
    <g id="card-corner-vein" filter="url(#branchShadow)">
      <path d="{seam_core}" fill="url(#goldDeepBase)" />
      <path d="{seam_core}" fill="url(#goldBodyShimmer)" filter="url(#goldSparkleFilter)" />
      <path d="{seam_crest}" fill="url(#goldSpecularCrest)" />
    </g>
"""
        card_stroke = "rgba(180, 140, 50, 0.55)"
        title_color = "#14171d"
        sku_color = "#8b6419"
        price_color = "#0e1116"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
{get_svg_defs(w, h)}

  <clipPath id="cardClip">
    <rect x="0" y="0" width="{w}" height="{h}" rx="{rx}" ry="{rx}" />
  </clipPath>

  <g clip-path="url(#cardClip)">
    {stone_content}

    <!-- Drive-to-Store UI Overlay -->
    <rect x="18" y="68" width="344" height="200" rx="16" fill="rgba(10, 14, 20, 0.40)" stroke="rgba(255, 255, 255, 0.12)" stroke-dasharray="4 4" />
    <text x="190" y="174" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="12" font-weight="700" fill="rgba(240, 240, 240, 0.70)" letter-spacing="2" text-anchor="middle">FOTO DEL PRODUCTO</text>

    <!-- Top Badge Row -->
    <rect x="18" y="18" width="154" height="32" rx="16" fill="rgba(6, 40, 24, 0.85)" stroke="#10b981" stroke-width="1.2" />
    <circle cx="32" cy="34" r="4.5" fill="#10b981" />
    <text x="44" y="38" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="800" fill="#34d399" letter-spacing="0.5">EN STOCK EN TIENDA</text>

    <rect x="238" y="18" width="124" height="32" rx="16" fill="rgba(15, 20, 28, 0.85)" stroke="rgba(255, 255, 255, 0.15)" stroke-width="1" />
    <text x="300" y="38" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="600" fill="#e2e8f0" text-anchor="middle">Pasillo 2 · 48 un.</text>

    <!-- Product Details -->
    <text x="20" y="296" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="800" fill="{sku_color}" letter-spacing="1.5">SKU: MAYTE-9021 · LÍNEA HOGAR</text>
    <text x="20" y="324" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="20" font-weight="900" fill="{title_color}">Set Tazas Cerámica Marquina</text>

    <!-- Dual Pricing Box (Frosted Acrylic) -->
    <rect x="18" y="344" width="344" height="92" rx="14" fill="rgba(10, 14, 20, 0.72)" stroke="rgba(218, 175, 78, 0.35)" stroke-width="1" />
    
    <text x="36" y="370" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="700" fill="#94a3b8" letter-spacing="1">PRECIO DETALLE</text>
    <text x="36" y="406" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="28" font-weight="900" fill="#ffffff">$4.990</text>
    <text x="36" y="424" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="500" fill="#64748b">c/u de 1 a 2 un.</text>

    <rect x="204" y="358" width="76" height="18" rx="9" fill="rgba(218, 175, 78, 0.25)" stroke="rgba(218, 175, 78, 0.6)" stroke-width="0.8" />
    <text x="242" y="371" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="9" font-weight="800" fill="#f6d57b" letter-spacing="1" text-anchor="middle">MAYORISTA</text>
    <text x="204" y="406" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="28" font-weight="900" fill="#f6d57b">$3.290</text>
    <text x="204" y="424" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="10" font-weight="600" fill="#fcd34d">Desde 3 un. surtidas</text>

    <text x="190" y="460" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="11" font-weight="500" fill="#cbd5e1" text-anchor="middle">✓ Stock y precio verificados hoy a las 11:30 hrs</text>

    <!-- WhatsApp CTA Button -->
    <rect x="18" y="480" width="344" height="54" rx="14" fill="url(#goldBodyShimmer)" filter="url(#branchShadow)" />
    <text x="190" y="513" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif" font-size="14" font-weight="900" fill="#201504" letter-spacing="1" text-anchor="middle">APARTAR Y RETIRAR EN TIENDA</text>
  </g>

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

    # 2. Portrait Background
    portrait_svg = build_portrait_texture()
    portrait_path = ASSETS_DIR / "kintsugi-split-marble-portrait.svg"
    portrait_path.write_text(portrait_svg, encoding="utf-8")
    (PENPOT_ASSETS / "kintsugi-split-marble-portrait.svg").write_text(portrait_svg, encoding="utf-8")

    # 3. Cards
    for variant in ["split", "retail", "wholesale"]:
        card_svg = build_card_svg(variant)
        c_path = ASSETS_DIR / f"kintsugi-card-{variant}.svg"
        c_path.write_text(card_svg, encoding="utf-8")
        (PENPOT_ASSETS / f"kintsugi-card-{variant}.svg").write_text(card_svg, encoding="utf-8")

    # Render PNGs
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()

        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(desktop_path.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "kintsugi-split-marble-full.png"))

        page.set_viewport_size({"width": 800, "height": 1200})
        page.goto(portrait_path.as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "kintsugi-split-marble-portrait.png"))

        for variant in ["split", "retail", "wholesale"]:
            c_svg_path = ASSETS_DIR / f"kintsugi-card-{variant}.svg"
            page.set_viewport_size({"width": 380, "height": 560})
            page.goto(c_svg_path.as_uri())
            page.screenshot(path=str(PREVIEWS_DIR / f"kintsugi-card-{variant}.png"))

        browser.close()

    print("Success! All textures and cards generated and rendered.")


if __name__ == "__main__":
    main()
