"""Procedural generator for Retail Black and Wholesale White Kintsugi Marble SVG components.
Produces:
- design/assets/retail-black-marble-gold.svg
- design/assets/wholesale-white-marble-gold.svg
"""
import math
import random
from pathlib import Path

random.seed(42)

W, H = 1200, 800
ASSETS_DIR = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design\assets")
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def fracture_path(start, end, depth=4, roughness=0.22):
    """Generates an organic jagged fracture polyline between two points."""
    pts = [start, end]
    for _ in range(depth):
        next_pts = [pts[0]]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1
            nx, ny = -dy / length, dx / length
            disp = random.choice([-1, 1]) * random.uniform(0.08, roughness) * length
            mid_x = (x1 + x2) / 2 + nx * disp
            mid_y = (y1 + y2) / 2 + ny * disp
            next_pts.append((mid_x, mid_y))
            next_pts.append((x2, y2))
        pts = next_pts
    return pts


def to_svg_ribbon(points, width, norm_offset=0.0):
    """Creates a variable-width ribbon polygon around polyline points."""
    left, right = [], []
    n = len(points)
    for i, (x, y) in enumerate(points):
        px, py = points[max(i - 1, 0)]
        qx, qy = points[min(i + 1, n - 1)]
        dx, dy = qx - px, qy - py
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length

        t = i / (n - 1)
        # Gentle taper at extremities
        taper = min(1.0, t * 4, (1 - t) * 4) * 0.4 + 0.6
        w = width * taper * random.uniform(0.85, 1.25) / 2

        cx = x + nx * norm_offset
        cy = y + ny * norm_offset

        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    pts = left + right[::-1]
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


def to_stroke_path(points):
    return "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in points)


# Define fracture network matching the reference photos
# 1. Main diagonal lightning trunk
trunk1 = fracture_path((-40, 120), (1240, 680), depth=5, roughness=0.18)
# 2. Top-right cross trunk
trunk2 = fracture_path((780, -30), (1240, 320), depth=4, roughness=0.20)
# 3. Bottom-left cross branch
trunk3 = fracture_path((-30, 520), (520, 830), depth=4, roughness=0.19)

# Secondary branching fissures
branches = [
    fracture_path((380, 310), (580, 80), depth=3, roughness=0.22),
    fracture_path((620, 420), (480, 720), depth=3, roughness=0.24),
    fracture_path((840, 510), (1050, 780), depth=3, roughness=0.20),
    fracture_path((240, 240), (80, 40), depth=3, roughness=0.22),
    fracture_path((950, 210), (1180, 80), depth=3, roughness=0.20),
    fracture_path((720, 460), (920, 340), depth=3, roughness=0.25),
]

# Capillary hairline veins
capillaries = [
    fracture_path((480, 190), (360, 120), depth=2, roughness=0.28),
    fracture_path((540, 580), (660, 640), depth=2, roughness=0.30),
    fracture_path((180, 380), (120, 490), depth=2, roughness=0.28),
    fracture_path((920, 600), (840, 720), depth=2, roughness=0.28),
    fracture_path((1080, 420), (1160, 490), depth=2, roughness=0.28),
]


def build_defs(is_dark=True):
    gold_id = "goldDark" if is_dark else "goldLight"
    return f"""  <defs>
    <!-- Rich Metallic Gold Gradient -->
    <linearGradient id="{gold_id}" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7a4d0e" />
      <stop offset="18%" stop-color="#bba26a" />
      <stop offset="42%" stop-color="#ffe39a" />
      <stop offset="68%" stop-color="#a48b57" />
      <stop offset="85%" stop-color="#f5d070" />
      <stop offset="100%" stop-color="#816a41" />
    </linearGradient>

    <!-- Specular Crest Light -->
    <linearGradient id="crestGlow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9" />
      <stop offset="60%" stop-color="#ffe39a" stop-opacity="0.75" />
      <stop offset="100%" stop-color="#bba26a" stop-opacity="0.2" />
    </linearGradient>

    <!-- Atmospheric Glow -->
    <filter id="goldAura" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="5" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" mode="over" />
    </filter>
  </defs>"""


# ==========================================
# 1. GENERATE RETAIL BLACK MARBLE
# ==========================================
gold_id_black = "goldDark"
black_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">
{build_defs(is_dark=True)}
  <!-- Stone Foundation: Obsidian Dark -->
  <rect width="{W}" height="{H}" fill="#101216" />

  <!-- Natural Marble Cloud Layers & Tonal Variations -->
  <path d="M 0,0 C 300,100 500,50 800,200 C 1100,350 1200,150 1200,0 Z" fill="#181b22" opacity="0.65" />
  <path d="M 0,400 C 350,300 700,600 1200,500 L 1200,800 L 0,800 Z" fill="#15171d" opacity="0.8" />
  <path d="M 400,200 C 650,250 800,450 1000,380 C 1150,320 900,150 700,100 Z" fill="#1e222b" opacity="0.45" />

  <!-- Subtle Grey Natural Micro-Veining (Pre-Kintsugi Stone Cracks) -->
  <path d="{to_stroke_path(fracture_path((100, 700), (900, 100), 3, 0.25))}" fill="none" stroke="#2b303d" stroke-width="1.8" opacity="0.5" />
  <path d="{to_stroke_path(fracture_path((300, 50), (1100, 750), 3, 0.22))}" fill="none" stroke="#222631" stroke-width="1.4" opacity="0.6" />

  <!-- Kintsugi Deep Shadow Bed (3D Crevice under fractures) -->
  <path d="{to_svg_ribbon(trunk1, 19, norm_offset=-3.0)}" fill="#050608" opacity="0.85" />
  <path d="{to_svg_ribbon(trunk2, 16, norm_offset=-2.5)}" fill="#050608" opacity="0.8" />
  <path d="{to_svg_ribbon(trunk3, 16, norm_offset=-2.5)}" fill="#050608" opacity="0.8" />

  <!-- Branch Veins Shadow -->
  {''.join(f'<path d="{to_svg_ribbon(b, 9, norm_offset=-1.8)}" fill="#050608" opacity="0.75" />' for b in branches)}

  <!-- Secondary Branches (Molten Gold) -->
  {''.join(f'<path d="{to_svg_ribbon(b, 6.5)}" fill="url(#{gold_id_black})" filter="url(#goldAura)" />' for b in branches)}

  <!-- Capillaries (Hairline Gold Veins) -->
  {''.join(f'<path d="{to_svg_ribbon(c, 2.8)}" fill="url(#{gold_id_black})" />' for c in capillaries)}

  <!-- Main Heavy Trunks (Molten Gold Seam: 13-15px) -->
  <path d="{to_svg_ribbon(trunk3, 11.0)}" fill="url(#{gold_id_black})" filter="url(#goldAura)" />
  <path d="{to_svg_ribbon(trunk2, 11.5)}" fill="url(#{gold_id_black})" filter="url(#goldAura)" />
  <path d="{to_svg_ribbon(trunk1, 14.0)}" fill="url(#{gold_id_black})" filter="url(#goldAura)" />

  <!-- Specular 3D Ridge Highlight on Gold -->
  <path d="{to_svg_ribbon(trunk1, 4.5, norm_offset=1.5)}" fill="url(#crestGlow)" />
  <path d="{to_svg_ribbon(trunk1, 1.8, norm_offset=1.0)}" fill="#ffffff" opacity="0.9" />
  <path d="{to_svg_ribbon(trunk2, 3.8, norm_offset=1.2)}" fill="url(#crestGlow)" />
  <path d="{to_svg_ribbon(trunk3, 3.8, norm_offset=1.2)}" fill="url(#crestGlow)" />
</svg>
"""

# ==========================================
# 2. GENERATE WHOLESALE WHITE MARBLE
# ==========================================
gold_id_white = "goldLight"
white_svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%">
{build_defs(is_dark=False)}
  <!-- Stone Foundation: Carrara White -->
  <rect width="{W}" height="{H}" fill="#f6f7f9" />

  <!-- Natural Calacatta Smoky Grey Veins & Cloud Tiers -->
  <path d="M 0,0 C 400,120 700,80 1200,280 L 1200,0 Z" fill="#ebedf2" opacity="0.65" />
  <path d="M 0,350 C 450,280 800,550 1200,420 L 1200,800 L 0,800 Z" fill="#e4e7ee" opacity="0.55" />
  <path d="M 200,650 C 500,520 850,700 1200,620 L 1200,800 L 200,800 Z" fill="#d9dde6" opacity="0.4" />

  <!-- Soft Smoky Grey Natural Veining -->
  <path d="{to_stroke_path(fracture_path((50, 750), (950, 50), 3, 0.22))}" fill="none" stroke="#cfd3dc" stroke-width="2.5" opacity="0.5" />
  <path d="{to_stroke_path(fracture_path((250, 50), (1150, 720), 3, 0.24))}" fill="none" stroke="#c5cad5" stroke-width="1.8" opacity="0.5" />
  <path d="{to_stroke_path(fracture_path((600, 20), (1200, 350), 3, 0.25))}" fill="none" stroke="#d5d8e0" stroke-width="2.0" opacity="0.6" />

  <!-- Kintsugi Shadow Bed (Subtle Warm Shadow for high contrast on light stone) -->
  <path d="{to_svg_ribbon(trunk1, 18, norm_offset=-2.5)}" fill="#5c4d38" opacity="0.28" />
  <path d="{to_svg_ribbon(trunk2, 15, norm_offset=-2.0)}" fill="#5c4d38" opacity="0.25" />
  <path d="{to_svg_ribbon(trunk3, 15, norm_offset=-2.0)}" fill="#5c4d38" opacity="0.25" />

  <!-- Branch Veins Shadow -->
  {''.join(f'<path d="{to_svg_ribbon(b, 8.5, norm_offset=-1.5)}" fill="#5c4d38" opacity="0.22" />' for b in branches)}

  <!-- Secondary Branches (Molten Gold) -->
  {''.join(f'<path d="{to_svg_ribbon(b, 6.0)}" fill="url(#{gold_id_white})" filter="url(#goldAura)" />' for b in branches)}

  <!-- Capillaries (Hairline Gold Veins) -->
  {''.join(f'<path d="{to_svg_ribbon(c, 2.6)}" fill="url(#{gold_id_white})" />' for c in capillaries)}

  <!-- Main Heavy Trunks (Molten Gold Seam: 12-14px) -->
  <path d="{to_svg_ribbon(trunk3, 10.5)}" fill="url(#{gold_id_white})" filter="url(#goldAura)" />
  <path d="{to_svg_ribbon(trunk2, 11.0)}" fill="url(#{gold_id_white})" filter="url(#goldAura)" />
  <path d="{to_svg_ribbon(trunk1, 13.5)}" fill="url(#{gold_id_white})" filter="url(#goldAura)" />

  <!-- Specular 3D Ridge Highlight on Gold -->
  <path d="{to_svg_ribbon(trunk1, 4.2, norm_offset=1.2)}" fill="url(#crestGlow)" />
  <path d="{to_svg_ribbon(trunk1, 1.6, norm_offset=0.8)}" fill="#ffffff" opacity="0.95" />
  <path d="{to_svg_ribbon(trunk2, 3.5, norm_offset=1.0)}" fill="url(#crestGlow)" />
  <path d="{to_svg_ribbon(trunk3, 3.5, norm_offset=1.0)}" fill="url(#crestGlow)" />
</svg>
"""

out_black = ASSETS_DIR / "retail-black-marble-gold.svg"
out_white = ASSETS_DIR / "wholesale-white-marble-gold.svg"

out_black.write_text(black_svg, encoding="utf-8")
out_white.write_text(white_svg, encoding="utf-8")

print(f"Generated Retail Black Marble SVG: {out_black} ({len(black_svg)} bytes)")
print(f"Generated Wholesale White Marble SVG: {out_white} ({len(white_svg)} bytes)")
