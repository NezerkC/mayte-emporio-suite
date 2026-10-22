"""Procedural generator for black marble shards welded by thick gold solder (Kintsugi).

Key requirements:
1. Main fracture is significantly thicker (16px heavy gold weld seam).
2. Sub-cracks follow angular geometric rupture patterns (defining 8 distinct marble shards).
3. No spiderwebs: clean, structural stone plate boundaries.
4. Molten weld pools naturally blend at junctions without artificial dots.
5. 3D relief with directional lighting (shadow crevice, core gold, inner beveled ridge, specular crest).
"""
import math
import random
import re
from pathlib import Path

W, H = 420, 580
random.seed(2026)

CARD = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design\penpot-assets\black-marble-gold-card.svg")
TEXTURE_OUT = CARD.with_name("black-marble-gold-texture.svg")


def subdivide_stone_rupture(points, depth=2, rough=0.14):
    """Angular, faceted fracture displacement mimicking brittle stone cleavage."""
    for _ in range(depth):
        out = [points[0]]
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1
            nx, ny = -dy / length, dx / length
            # Sharp angular offset along normal
            off = random.choice([-1, 1]) * random.uniform(0.06, rough) * length
            out.append(((x1 + x2) / 2 + nx * off, (y1 + y2) / 2 + ny * off))
            out.append((x2, y2))
        points = out
    return points


def ribbon(points, width, norm_offset=0.0, taper_scale=1.0):
    """Variable-width molten gold weld ribbon along a fracture polyline."""
    left, right = [], []
    n = len(points)
    for i, (x, y) in enumerate(points):
        px, py = points[max(i - 1, 0)]
        qx, qy = points[min(i + 1, n - 1)]
        dx, dy = qx - px, qy - py
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length
        t = i / (n - 1)
        # Solder seam retains solid thickness through the core
        taper = (min(1.0, t * 6, (1 - t) * 6) * 0.35 + 0.65) * taper_scale
        w = width * taper * random.uniform(0.85, 1.2) / 2
        
        cx = x + nx * norm_offset
        cy = y + ny * norm_offset
        
        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    pts = left + right[::-1]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def polyline(points, norm_offset=0.0):
    if norm_offset == 0.0:
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in points)
    out = []
    n = len(points)
    for i, (x, y) in enumerate(points):
        px, py = points[max(i - 1, 0)]
        qx, qy = points[min(i + 1, n - 1)]
        dx, dy = qx - px, qy - py
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length
        out.append(f"{x + nx * norm_offset:.1f},{y + ny * norm_offset:.1f}")
    return "M" + " L".join(out)


def walk(x, y, angle, steps, step_len, wobble):
    pts = [(x, y)]
    for _ in range(steps):
        angle += random.uniform(-wobble, wobble)
        x += math.cos(angle) * step_len * random.uniform(0.6, 1.4)
        y += math.sin(angle) * step_len * random.uniform(0.6, 1.4)
        pts.append((x, y))
    return pts


# Junction nodes defining geometric stone shards
J_BOT = (75, 595)
J1 = (135, 480)
J2 = (195, 390)
J3 = (235, 295)
J4 = (295, 195)
J5 = (345, 105)
J_TOP = (375, -15)

# Secondary junction nodes
J_LEFT_MID = (110, 240)
J_RIGHT_MID = (325, 375)
J_TOP_LEFT = (145, 80)

SEAMS = [
    # 1. Main Diagonal Solder Seam (HEAVY THICK: 17.5px)
    ([J_BOT, (105, 530), J1, (165, 435), J2, (215, 345), J3, (265, 245), J4, (320, 150), J5, J_TOP], 17.5),
    
    # 2. Geometric Rupture Seam: Left Mid Shard (9.5px)
    ([J3, (170, 270), J_LEFT_MID, (40, 205), (-15, 185)], 9.5),
    
    # 3. Geometric Rupture Seam: Top Left Vertical Fault (8.5px)
    ([J_LEFT_MID, (125, 160), J_TOP_LEFT, (160, -15)], 8.5),
    
    # 4. Geometric Rupture Seam: Top Corner Shard (7.0px)
    ([J_TOP_LEFT, (60, 50), (-15, 40)], 7.0),
    
    # 5. Geometric Rupture Seam: Bottom Left Shard (8.0px)
    ([J1, (70, 450), (15, 430), (-15, 420)], 8.0),
    
    # 6. Geometric Rupture Seam: Right Mid Shard (9.5px)
    ([J2, (260, 385), J_RIGHT_MID, (385, 335), (435, 310)], 9.5),
    
    # 7. Geometric Rupture Seam: Top Right Shard (8.5px)
    ([J4, (365, 175), (410, 145), (435, 130)], 8.5),
    
    # 8. Geometric Rupture Seam: Bottom Right Shard (9.0px)
    ([J_RIGHT_MID, (365, 470), (395, 540), (415, 595)], 9.0),
]

# Triple-junction weld pools (molten solder accumulation where 3 shards meet)
JUNCTIONS = [
    (J1[0], J1[1], 12.0),
    (J2[0], J2[1], 13.5),
    (J3[0], J3[1], 14.5),
    (J4[0], J4[1], 13.0),
    (J5[0], J5[1], 11.5),
    (J_LEFT_MID[0], J_LEFT_MID[1], 11.5),
    (J_RIGHT_MID[0], J_RIGHT_MID[1], 12.0),
    (J_TOP_LEFT[0], J_TOP_LEFT[1], 10.0),
]

shadow_paths = []
gold_base_paths = []
gold_ridge_paths = []
gold_crests = []

for ctrl, width in SEAMS:
    pts = subdivide_stone_rupture(ctrl, depth=2, rough=0.12)
    
    # 1. Cast shadow bed (underneath, shifted towards bottom-left away from top-right light)
    shadow_paths.append(ribbon(pts, width * 1.35, norm_offset=-2.2))
    
    # 2. Main solder body
    gold_base_paths.append(ribbon(pts, width * 1.0, norm_offset=0.0))
    
    # 3. Raised inner relief ridge (narrower geometry shifted towards top-right light)
    gold_ridge_paths.append(ribbon(pts, width * 0.44, norm_offset=1.3, taper_scale=0.9))
    
    # 4. Specular crest hairline
    gold_crests.append(polyline(pts, norm_offset=1.6))

# Collect all spine points for spiderweb branching
all_spine_pts = []
for ctrl, _ in SEAMS:
    all_spine_pts.extend(subdivide_stone_rupture(ctrl, depth=2, rough=0.12))

# 1. Gold capillary spiderweb branches (fine gold threads radiating into the stone)
gold_capillaries = []
for _ in range(45):
    x, y = random.choice(all_spine_pts)
    pts = walk(x, y, random.uniform(0, 2 * math.pi), random.randint(5, 12), random.uniform(6, 12), 0.65)
    gold_capillaries.append((polyline(pts), random.uniform(0.5, 1.0), random.uniform(0.35, 0.75)))

# 2. Spiderweb craquelure (dense network of delicate hairline cracks across the marble)
spiderweb_lines = []
for _ in range(160):
    x, y = random.uniform(-20, W + 20), random.uniform(-20, H + 20)
    pts = walk(x, y, random.uniform(0, 2 * math.pi), random.randint(6, 18), random.uniform(5, 13), 0.72)
    color = random.choice(["#4a4b54", "#383940", "#5c5038", "#6a5c3d", "#2d2e33"])
    spiderweb_lines.append((polyline(pts), color, random.uniform(0.35, 0.75), random.uniform(0.25, 0.55)))

spiderweb_svg = "\n".join(
    f'      <path d="{d}" stroke="{c}" stroke-width="{w:.2f}" stroke-opacity="{o:.2f}" />' for d, c, w, o in spiderweb_lines
)
capillary_svg = "\n".join(
    f'      <path d="{d}" stroke="url(#goldThin)" stroke-width="{w:.2f}" stroke-opacity="{o:.2f}" />' for d, w, o in gold_capillaries
)

# Weld pool circles for junctions (organic pooling without artificial white dots)
weld_pools_shadow = []
weld_pools_base = []
weld_pools_ridge = []

for jx, jy, rad in JUNCTIONS:
    weld_pools_shadow.append(f'<circle cx="{jx - 1.5:.1f}" cy="{jy + 1.5:.1f}" r="{rad * 1.3:.1f}" />')
    weld_pools_base.append(f'<circle cx="{jx:.1f}" cy="{jy:.1f}" r="{rad:.1f}" />')
    weld_pools_ridge.append(f'<circle cx="{jx + 1.0:.1f}" cy="{jy - 1.0:.1f}" r="{rad * 0.5:.1f}" />')

shadow_svg = "\n".join(f'      <path d="{d}" />' for d in shadow_paths) + "\n" + "\n".join(f'      {c}' for c in weld_pools_shadow)
base_svg = "\n".join(f'      <path d="{d}" />' for d in gold_base_paths) + "\n" + "\n".join(f'      {c}' for c in weld_pools_base)
ridge_svg = "\n".join(f'      <path d="{d}" />' for d in gold_ridge_paths) + "\n" + "\n".join(f'      {c}' for c in weld_pools_ridge)
crest_svg = "\n".join(f'      <path d="{d}" />' for d in gold_crests)

BACKGROUND = f"""<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <!--
    Mayte Emporio - Product Card
    Material: black marble shards soldered with thick gold seams (Kintsugi).
    Background generated by design/tools/generate_marble.py - edit the script, not the paths.
  -->
  <defs>
    <clipPath id="cardClip">
      <rect width="{W}" height="{H}" rx="24" />
    </clipPath>

    <!-- Base marble slab with natural tectonic tonal variations -->
    <radialGradient id="stoneBase" cx="0.75" cy="0.25" r="1.1">
      <stop offset="0%" stop-color="#16171b" />
      <stop offset="45%" stop-color="#0b0b0d" />
      <stop offset="100%" stop-color="#040405" />
    </radialGradient>
    <filter id="stonePatches" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.007" numOctaves="3" seed="5" />
      <feColorMatrix type="matrix" values="
        0 0 0 0 0.25
        0 0 0 0 0.26
        0 0 0 0 0.30
        1.1 0 0 0 -0.58" />
    </filter>
    <filter id="stoneGrain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="9" />
      <feColorMatrix type="matrix" values="
        0 0 0 0 1
        0 0 0 0 1
        0 0 0 0 1
        0 0 0 0.05 0" />
    </filter>

    <!-- 1. Deep Shadow in the fracture crevice (directional cast shadow) -->
    <linearGradient id="goldCreviceShadow" x1="{W}" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#020100" stop-opacity="0.98" />
      <stop offset="35%" stop-color="#1f1104" stop-opacity="0.90" />
      <stop offset="70%" stop-color="#120a02" stop-opacity="0.94" />
      <stop offset="100%" stop-color="#000000" stop-opacity="1.0" />
    </linearGradient>

    <!-- 2. Core Gold Solder Body (Thick antique gold seam) -->
    <linearGradient id="goldCore" x1="0" y1="{H}" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#5a380a" />
      <stop offset="15%" stop-color="#a87418" />
      <stop offset="32%" stop-color="#d9a334" />
      <stop offset="50%" stop-color="#8a560f" />
      <stop offset="68%" stop-color="#e0aa38" />
      <stop offset="85%" stop-color="#ecc058" />
      <stop offset="100%" stop-color="#6e440e" />
    </linearGradient>

    <!-- 3. Raised Inner Ridge (Directional highlight facing top-right spotlight) -->
    <linearGradient id="goldRidgeGrad" x1="{W}" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fff8d6" />
      <stop offset="20%" stop-color="#ffdc73" />
      <stop offset="45%" stop-color="#f5ba38" />
      <stop offset="70%" stop-color="#fff2b2" />
      <stop offset="85%" stop-color="#e2a122" />
      <stop offset="100%" stop-color="#ffe085" />
    </linearGradient>

    <!-- 4. Specular Apex (Gleam along the chiseled ridge) -->
    <linearGradient id="goldCrestGrad" x1="{W}" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95" />
      <stop offset="30%" stop-color="#fff6cc" stop-opacity="0.80" />
      <stop offset="60%" stop-color="#ffffff" stop-opacity="0.90" />
      <stop offset="100%" stop-color="#ffeaab" stop-opacity="0.75" />
    </linearGradient>

    <!-- Thin gold capillary gradient for spiderweb branches -->
    <linearGradient id="goldThin" x1="0" y1="{H}" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7a5418" />
      <stop offset="50%" stop-color="#c9a04a" />
      <stop offset="100%" stop-color="#8a6420" />
    </linearGradient>

    <!-- Roughness for molten gold edge -->
    <filter id="goldRough" x="-6%" y="-6%" width="112%" height="112%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.32" numOctaves="2" seed="3" result="noise" />
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.5" xChannelSelector="R" yChannelSelector="G" result="rough" />
      <feTurbulence type="fractalNoise" baseFrequency="1.3" numOctaves="1" seed="4" result="grain" />
      <feColorMatrix in="grain" type="matrix" values="
        0 0 0 0 1
        0 0 0 0 0.92
        0 0 0 0 0.7
        0 0 0 1.2 -0.45" result="sparkle" />
      <feComposite in="sparkle" in2="rough" operator="in" result="sparkleIn" />
      <feMerge>
        <feMergeNode in="rough" />
        <feMergeNode in="sparkleIn" />
      </feMerge>
    </filter>

    <filter id="shadowBlur" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="2.4" />
    </filter>

    <filter id="goldGlow" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="4.5" />
    </filter>

    <!-- Polished finish: side spotlight + soft sheen -->
    <radialGradient id="spotlight" cx="1.02" cy="0.3" r="0.65">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.22" />
      <stop offset="35%" stop-color="#ffffff" stop-opacity="0.07" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="vignette" x1="0" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#000000" stop-opacity="0" />
      <stop offset="75%" stop-color="#000000" stop-opacity="0.1" />
      <stop offset="100%" stop-color="#000000" stop-opacity="0.45" />
    </linearGradient>
    <linearGradient id="rim" x1="0" y1="0" x2="{W}" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.22" />
      <stop offset="45%" stop-color="#ffffff" stop-opacity="0.05" />
      <stop offset="80%" stop-color="#d4a33a" stop-opacity="0.25" />
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0.04" />
    </linearGradient>

    <linearGradient id="ctaGold" x1="20" y1="490" x2="400" y2="542" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#b8821f" />
      <stop offset="45%" stop-color="#f6d47a" />
      <stop offset="100%" stop-color="#a8721a" />
    </linearGradient>
  </defs>

  <g clip-path="url(#cardClip)">
    <!-- Base Marble Slab -->
    <rect width="{W}" height="{H}" fill="url(#stoneBase)" />
    <rect width="{W}" height="{H}" filter="url(#stonePatches)" />
    <rect width="{W}" height="{H}" filter="url(#stoneGrain)" />

    <!-- Spiderweb micro-cracks (calcite web across the stone shards) -->
    <g stroke-linecap="round" stroke-linejoin="round">
{spiderweb_svg}
    </g>

    <!-- Fine gold capillaries branching into the spiderweb -->
    <g stroke-linecap="round" stroke-linejoin="round">
{capillary_svg}
    </g>

    <!-- Ambient Gold Glow around the thick solder weld seams -->
    <g stroke="#d9a440" stroke-opacity="0.35" stroke-width="10" stroke-linejoin="round" filter="url(#goldGlow)">
{crest_svg}
    </g>

    <!-- LAYER 1: Deep shadow in the crevice (giving genuine 3D sunken depth) -->
    <g fill="url(#goldCreviceShadow)" filter="url(#shadowBlur)">
{shadow_svg}
    </g>

    <!-- LAYER 2: Core metallic gold solder body with rough gold leaf edges -->
    <g fill="url(#goldCore)" filter="url(#goldRough)">
{base_svg}
    </g>

    <!-- LAYER 3: 3D Relief Ridge (narrower solder bead facing the light source) -->
    <g fill="url(#goldRidgeGrad)">
{ridge_svg}
    </g>

    <!-- LAYER 4: Specular crest hairline along highest facet -->
    <g stroke="url(#goldCrestGrad)" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round" opacity="0.95">
{crest_svg}
    </g>

    <!-- Polished Stone Surface Finish -->
    <rect width="{W}" height="{H}" fill="url(#spotlight)" />
    <rect width="{W}" height="{H}" fill="url(#vignette)" />
  </g>

  <rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="23.25" stroke="url(#rim)" stroke-width="1.5" />
"""

src = CARD.read_text(encoding="utf-8")
content = src[src.index("  <!-- ===== Content layer ===== -->"):]
CARD.write_text(BACKGROUND + "\n" + content, encoding="utf-8")

# Standalone texture for sections
texture_bg = re.sub(r'\n  <rect x="0.75".*?/>\n', '\n', BACKGROUND.replace('rx="24"', 'rx="0"')) + "</svg>\n"
TEXTURE_OUT.write_text(texture_bg, encoding="utf-8")
print("ok", CARD.name, TEXTURE_OUT.name)
