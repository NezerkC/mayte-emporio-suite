"""Procedural generator for Dual Split Marble with Kintsugi Gold Seam.
Architecture:
- Left / Dark Half: Deep Obsidian Black Marble (Minorista / Retail).
- Right / Light Half: Crisp White Carrara Marble (Mayorista / Wholesale).
- Center Seam: 3D Molten Gold Kintsugi weld with specular ridge and organic fracture displacement.
"""
import math
import random
from pathlib import Path

random.seed(20261022)

W, H = 1440, 900
OUT_TEXTURE = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design\assets\kintsugi-split-marble-texture.svg")
OUT_TEXTURE.parent.mkdir(parents=True, exist_ok=True)


def subdivide(points, depth=3, rough=0.18):
    """Angular, faceted fracture displacement mimicking brittle stone cleavage."""
    for _ in range(depth):
        out = [points[0]]
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1
            nx, ny = -dy / length, dx / length
            off = random.choice([-1, 1]) * random.uniform(0.08, rough) * length
            out.append(((x1 + x2) / 2 + nx * off, (y1 + y2) / 2 + ny * off))
            out.append((x2, y2))
        points = out
    return points


def ribbon(points, width, norm_offset=0.0):
    """Variable-width molten gold weld ribbon along fracture polyline."""
    left, right = [], []
    n = len(points)
    for i, (x, y) in enumerate(points):
        px, py = points[max(i - 1, 0)]
        qx, qy = points[min(i + 1, n - 1)]
        dx, dy = qx - px, qy - py
        length = math.hypot(dx, dy) or 1
        nx, ny = -dy / length, dx / length
        t = i / (n - 1)
        taper = (min(1.0, t * 5, (1 - t) * 5) * 0.3 + 0.7)
        w = width * taper * random.uniform(0.85, 1.25) / 2

        cx = x + nx * norm_offset
        cy = y + ny * norm_offset

        left.append((cx + nx * w, cy + ny * w))
        right.append((cx - nx * w, cy - ny * w))
    pts = left + right[::-1]
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + " Z"


# Main diagonal dividing line from top-middle to bottom-middle-left
p_top = (780, -20)
p_mid1 = (720, 280)
p_mid2 = (660, 480)
p_mid3 = (590, 680)
p_bot = (520, 920)

seam_ctrl = [p_top, (750, 140), p_mid1, (690, 380), p_mid2, (620, 580), p_mid3, (550, 800), p_bot]
seam_pts = subdivide(seam_ctrl, depth=3, rough=0.15)

# Build polygon for Black Marble (Left side)
left_polygon_pts = [(-20, -20)] + seam_pts + [(-20, 920)]
left_polygon_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in left_polygon_pts) + " Z"

# Build polygon for White Marble (Right side)
right_polygon_pts = [(1460, -20)] + seam_pts + [(1460, 920)]
right_polygon_d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in right_polygon_pts) + " Z"

# Secondary branch veins
branch1 = subdivide([(p_mid1[0], p_mid1[1]), (860, 240), (980, 210), (1120, 190)], depth=2, rough=0.2)
branch2 = subdivide([(p_mid2[0], p_mid2[1]), (520, 440), (380, 410), (220, 390)], depth=2, rough=0.22)
branch3 = subdivide([(p_mid3[0], p_mid3[1]), (680, 740), (820, 790), (940, 820)], depth=2, rough=0.18)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <!-- Background filter for fine stone grain -->
    <filter id="stoneGrain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="4" result="noise" />
      <feColorMatrix type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 0.12 0" />
      <feBlend mode="multiply" in="SourceGraphic" in2="noise" />
    </filter>

    <linearGradient id="goldGradient" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#7a4d0e" />
      <stop offset="20%" stop-color="#bba26a" />
      <stop offset="45%" stop-color="#ffe39a" />
      <stop offset="70%" stop-color="#a48b57" />
      <stop offset="100%" stop-color="#dcc485" />
    </linearGradient>

    <linearGradient id="goldHighlight" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9" />
      <stop offset="50%" stop-color="#ffe39a" stop-opacity="0.8" />
      <stop offset="100%" stop-color="#bba26a" stop-opacity="0.2" />
    </linearGradient>

    <filter id="goldGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="6" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" mode="over" />
    </filter>
  </defs>

  <!-- Base Canvas -->
  <rect width="{W}" height="{H}" fill="#16191f" />

  <!-- 1. Left Side: Obsidian Black Marble (Minorista / Retail) -->
  <path d="{left_polygon_d}" fill="#121417" />
  <!-- Dark subtle stone texture shading -->
  <path d="{left_polygon_d}" fill="#1a1d24" opacity="0.45" />

  <!-- 2. Right Side: Carrara White Marble (Mayorista / Wholesale) -->
  <path d="{right_polygon_d}" fill="#f4f6f8" />
  <path d="{right_polygon_d}" fill="#e5e7ea" opacity="0.35" />

  <!-- Subtle natural stone veins in Carrara marble -->
  <path d="M 850,0 Q 940,300 1100,500 T 1350,900" fill="none" stroke="#cfcfcf" stroke-width="2.5" opacity="0.4" />
  <path d="M 1050,0 Q 1120,200 1280,400" fill="none" stroke="#d5d8dc" stroke-width="1.8" opacity="0.35" />

  <!-- Subtle natural stone veins in Obsidian marble -->
  <path d="M 450,0 Q 320,350 200,600 T 50,900" fill="none" stroke="#2a2e38" stroke-width="2.5" opacity="0.6" />

  <!-- 3. Kintsugi Seam Cast Shadow (Crevice under fracture) -->
  <path d="{ribbon(seam_pts, 24, norm_offset=-3.5)}" fill="#08090a" opacity="0.75" />

  <!-- 4. Secondary Branch Veins -->
  <path d="{ribbon(branch1, 7.5)}" fill="url(#goldGradient)" filter="url(#goldGlow)" />
  <path d="{ribbon(branch2, 8.0)}" fill="url(#goldGradient)" filter="url(#goldGlow)" />
  <path d="{ribbon(branch3, 7.0)}" fill="url(#goldGradient)" filter="url(#goldGlow)" />

  <!-- 5. Main Heavy Gold Solder Seam (Core molten gold: 18px) -->
  <path d="{ribbon(seam_pts, 18)}" fill="url(#goldGradient)" filter="url(#goldGlow)" />

  <!-- 6. Inner Ridge & Specular White-Gold Crest -->
  <path d="{ribbon(seam_pts, 7.5, norm_offset=1.2)}" fill="url(#goldHighlight)" />
  <path d="{ribbon(seam_pts, 2.5, norm_offset=0.8)}" fill="#ffffff" opacity="0.85" />
</svg>
"""

OUT_TEXTURE.write_text(svg, encoding="utf-8")
print(f"Generated texture: {OUT_TEXTURE} ({len(svg)} bytes)")
