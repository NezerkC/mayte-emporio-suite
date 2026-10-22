"""Procedural generator for the black marble + gold fracture card background.

3D Relief update:
- Analyzed real Portoro marble / Kintsugi lighting:
  Light comes from the top-right spotlight.
  The crack has physical chiseled depth:
  1. Sunken shadow bed (cast shadow in the crevice: #1d1105 to #3b2207)
  2. Core gold body (antique molten gold: #7a4d0e to #c99728)
  3. Raised inner relief ridge (smaller crack geometry offset toward the light: #fff2b0 to #d9a029)
  4. Specular crest line (chiseled edge highlight)
Output: updates black-marble-gold-texture.svg and black-marble-gold-card.svg.
"""
import math
import random
import re
from pathlib import Path

W, H = 420, 580
random.seed(20261022)

CARD = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design\penpot-assets\black-marble-gold-card.svg")
TEXTURE_OUT = CARD.with_name("black-marble-gold-texture.svg")


def subdivide(points, depth, rough):
    """Midpoint displacement to make straight segments look like fractures."""
    for _ in range(depth):
        out = [points[0]]
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1
            nx, ny = -dy / length, dx / length
            off = random.uniform(-rough, rough) * length
            out.append(((x1 + x2) / 2 + nx * off, (y1 + y2) / 2 + ny * off))
            out.append((x2, y2))
        points = out
    return points


def ribbon(points, width, norm_offset=0.0, taper_scale=1.0):
    """Variable-width polygon along a polyline with optional normal offset."""
    left, right = [], []
    n = len(points)
    for i, (x, y) in enumerate(points):
        px, py = points[max(i - 1, 0)]
        qx, qy = points[min(i + 1, n - 1)]
        dx, dy = qx - px, qy - py
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length
        t = i / (n - 1)
        taper = (min(1.0, t * 6, (1 - t) * 6) * 0.75 + 0.25) * taper_scale
        w = width * taper * random.uniform(0.65, 1.3) / 2
        
        # Center point shifted along normal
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


# Main fracture network (control points -> fractal subdivision)
MAIN = [
    ([(60, 600), (150, 470), (200, 380), (218, 300), (270, 230), (330, 140), (365, -15)], 6.2),
    ([(218, 300), (130, 222), (45, 150), (-15, 110)], 3.2),
    ([(270, 230), (195, 125), (150, 45), (118, -15)], 2.6),
    ([(200, 380), (300, 352), (380, 300), (435, 288)], 2.8),
    ([(330, 140), (390, 118), (435, 55)], 2.0),
    ([(300, 352), (332, 450), (400, 520), (435, 565)], 2.0),
    ([(-15, 330), (60, 362), (150, 470)], 1.6),
    ([(45, 150), (60, 60), (30, -15)], 1.3),
]

shadow_paths = []
gold_base_paths = []
gold_ridge_paths = []
gold_crests = []
branches = []
hairlines = []
spine_points = []

for ctrl, width in MAIN:
    pts = subdivide(ctrl, 4, 0.16)
    spine_points.extend(pts)
    
    # 1. Cast shadow in the fracture crevice (offset away from light, wider)
    shadow_paths.append(ribbon(pts, width * 1.35, norm_offset=-1.2))
    
    # 2. Main gold body
    gold_base_paths.append(ribbon(pts, width * 1.0, norm_offset=0.0))
    
    # 3. Smaller inner relief ridge (45% width, offset towards top-right light)
    gold_ridge_paths.append(ribbon(pts, width * 0.46, norm_offset=0.85, taper_scale=0.9))
    
    # 4. Specular crest hairline along the top-edge of the ridge
    gold_crests.append(polyline(pts, norm_offset=1.1))

# Thin gold capillaries branching off the main network
for _ in range(38):
    x, y = random.choice(spine_points)
    pts = walk(x, y, random.uniform(0, 2 * math.pi), random.randint(4, 10), random.uniform(5, 11), 0.6)
    branches.append((polyline(pts), random.uniform(0.35, 0.9), random.uniform(0.35, 0.8)))

# Faint grey/olive hairline cracks across the stone (craquelure)
for _ in range(150):
    x, y = random.uniform(-20, W + 20), random.uniform(-20, H + 20)
    pts = walk(x, y, random.uniform(0, 2 * math.pi), random.randint(6, 16), random.uniform(6, 13), 0.7)
    color = random.choice(["#4a4b53", "#3a3b42", "#55565e", "#5a4c2e"])
    hairlines.append((polyline(pts), color, random.uniform(0.3, 0.7), random.uniform(0.25, 0.55)))

hair_svg = "\n".join(
    f'      <path d="{d}" stroke="{c}" stroke-width="{w:.2f}" stroke-opacity="{o:.2f}" />' for d, c, w, o in hairlines
)
branch_svg = "\n".join(
    f'      <path d="{d}" stroke="url(#goldThin)" stroke-width="{w:.2f}" stroke-opacity="{o:.2f}" />' for d, w, o in branches
)

shadow_svg = "\n".join(f'      <path d="{d}" />' for d in shadow_paths)
base_svg = "\n".join(f'      <path d="{d}" />' for d in gold_base_paths)
ridge_svg = "\n".join(f'      <path d="{d}" />' for d in gold_ridge_paths)
crest_svg = "\n".join(f'      <path d="{d}" />' for d in gold_crests)

BACKGROUND = f"""<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" xmlns="http://www.w3.org/2000/svg">
  <!--
    Mayte Emporio - Product Card
    Material: polished black marble with 3D chiseled gold-filled fractures (kintsugi relief).
    Background generated by design/tools/generate_marble.py - edit the script, not the paths.
  -->
  <defs>
    <clipPath id="cardClip">
      <rect width="{W}" height="{H}" rx="24" />
    </clipPath>

    <!-- Stone body: near-black with larger lighter/darker patches -->
    <radialGradient id="stoneBase" cx="0.75" cy="0.25" r="1.1">
      <stop offset="0%" stop-color="#16171b" />
      <stop offset="45%" stop-color="#0b0b0d" />
      <stop offset="100%" stop-color="#040405" />
    </radialGradient>
    <filter id="stonePatches" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.008" numOctaves="3" seed="5" />
      <feColorMatrix type="matrix" values="
        0 0 0 0 0.24
        0 0 0 0 0.25
        0 0 0 0 0.29
        1.1 0 0 0 -0.58" />
    </filter>
    <!-- Micro grain so the stone does not look like flat plastic -->
    <filter id="stoneGrain" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="9" />
      <feColorMatrix type="matrix" values="
        0 0 0 0 1
        0 0 0 0 1
        0 0 0 0 1
        0 0 0 0.05 0" />
    </filter>

    <!-- 1. Deep Shadow in the fracture crevice (shading opposite light) -->
    <linearGradient id="goldCreviceShadow" x1="{W}" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#050301" stop-opacity="0.95" />
      <stop offset="40%" stop-color="#241405" stop-opacity="0.85" />
      <stop offset="75%" stop-color="#120a02" stop-opacity="0.90" />
      <stop offset="100%" stop-color="#020100" stop-opacity="0.98" />
    </linearGradient>

    <!-- 2. Core Gold Body Gradient (Molten antique gold) -->
    <linearGradient id="goldCore" x1="0" y1="{H}" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#5a380a" />
      <stop offset="18%" stop-color="#a67119" />
      <stop offset="35%" stop-color="#d49e31" />
      <stop offset="52%" stop-color="#8a560f" />
      <stop offset="70%" stop-color="#dca535" />
      <stop offset="85%" stop-color="#e8b951" />
      <stop offset="100%" stop-color="#69400d" />
    </linearGradient>

    <!-- 3. Raised Inner Ridge Gradient (Illuminated 3D facet facing light) -->
    <linearGradient id="goldRidgeGrad" x1="{W}" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#fff8d6" />
      <stop offset="22%" stop-color="#ffd566" />
      <stop offset="48%" stop-color="#f5ba38" />
      <stop offset="70%" stop-color="#fff0ab" />
      <stop offset="88%" stop-color="#e2a122" />
      <stop offset="100%" stop-color="#ffd875" />
    </linearGradient>

    <!-- 4. Specular Apex (Gleam along the chiseled ridge) -->
    <linearGradient id="goldCrestGrad" x1="{W}" y1="0" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9" />
      <stop offset="30%" stop-color="#fff4c2" stop-opacity="0.75" />
      <stop offset="60%" stop-color="#ffffff" stop-opacity="0.85" />
      <stop offset="100%" stop-color="#ffe699" stop-opacity="0.6" />
    </linearGradient>

    <linearGradient id="goldThin" x1="0" y1="{H}" x2="{W}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7a5418" />
      <stop offset="50%" stop-color="#c9a04a" />
      <stop offset="100%" stop-color="#8a6420" />
    </linearGradient>

    <!-- Rough, granular gold edges (gold leaf micro-sparkle) -->
    <filter id="goldRough" x="-8%" y="-8%" width="116%" height="116%" color-interpolation-filters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.35" numOctaves="2" seed="3" result="noise" />
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="2.2" xChannelSelector="R" yChannelSelector="G" result="rough" />
      <feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="4" result="grain" />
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

    <!-- Subtle bevel blur for shadow bed -->
    <filter id="shadowBlur" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="1.8" />
    </filter>

    <filter id="goldGlow" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="3.5" />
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
    <!-- Stone -->
    <rect width="{W}" height="{H}" fill="url(#stoneBase)" />
    <rect width="{W}" height="{H}" filter="url(#stonePatches)" />
    <rect width="{W}" height="{H}" filter="url(#stoneGrain)" />

    <!-- Hairline craquelure -->
    <g stroke-linecap="round" stroke-linejoin="round">
{hair_svg}
    </g>

    <!-- Gold capillaries -->
    <g stroke-linecap="round" stroke-linejoin="round">
{branch_svg}
    </g>

    <!-- Warm gold ambient glow around cracks -->
    <g stroke="#d9a440" stroke-opacity="0.32" stroke-width="6" stroke-linejoin="round" filter="url(#goldGlow)">
{crest_svg}
    </g>

    <!-- LAYER 1: Deep shadow in the crevice (giving 3D cavity depth) -->
    <g fill="url(#goldCreviceShadow)" filter="url(#shadowBlur)">
{shadow_svg}
    </g>

    <!-- LAYER 2: Core metallic gold body with rough gold leaf edges -->
    <g fill="url(#goldCore)" filter="url(#goldRough)">
{base_svg}
    </g>

    <!-- LAYER 3: 3D Relief Ridge (narrower crack geometry facing the light source) -->
    <g fill="url(#goldRidgeGrad)">
{ridge_svg}
    </g>

    <!-- LAYER 4: Specular crest hairline (sharp light reflections on highest facet) -->
    <g stroke="url(#goldCrestGrad)" stroke-width="0.85" stroke-linecap="round" stroke-linejoin="round" opacity="0.92">
{crest_svg}
    </g>

    <!-- Polished Finish -->
    <rect width="{W}" height="{H}" fill="url(#spotlight)" />
    <rect width="{W}" height="{H}" fill="url(#vignette)" />
  </g>

  <rect x="0.75" y="0.75" width="{W - 1.5}" height="{H - 1.5}" rx="23.25" stroke="url(#rim)" stroke-width="1.5" />
"""

src = CARD.read_text(encoding="utf-8")
content = src[src.index("  <!-- ===== Content layer ===== -->"):]
CARD.write_text(BACKGROUND + "\n" + content, encoding="utf-8")

# Standalone texture (no card content) for landing page backgrounds
texture_bg = re.sub(r'\n  <rect x="0.75".*?/>\n', '\n', BACKGROUND.replace('rx="24"', 'rx="0"')) + "</svg>\n"
TEXTURE_OUT.write_text(texture_bg, encoding="utf-8")
print("ok", CARD.name, TEXTURE_OUT.name)
