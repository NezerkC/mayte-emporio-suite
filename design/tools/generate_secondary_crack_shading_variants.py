"""Generator for 3 Distinct Shading & Lighting Techniques on Secondary Kintsugi Cracks.
Target: design/assets/bg-black-portoro-gold.svg (and variants)
Scope: Only modifies shadows and lighting on secondary cracks (Tiers 1, 2, 3, 4).
Stone texture, sector lighting, and coordinate geometry are strictly preserved.

Approaches:
1. 'chiseled': Directional Chiseled Relief (Luz Direccional Unilateral a 45°)
2. 'sunken': Deep Inset Cavity / Ambient Occlusion (Oclusión Bipolar Simétrica en V-Groove)
3. 'radiant': Radiant Emissive Kintsugi (Resplandor Ámbar Emisivo / Golden Bloom)
"""
import math
import random
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design")
ASSETS_DIR = ROOT / "assets"
PREVIEWS_DIR = ROOT / "previews"
PENPOT_ASSETS = ROOT / "penpot-assets"
ARTIFACTS_DIR = Path(r"C:\Users\lolpl\.gemini\antigravity\brain\a19c704d-add1-4a67-93e1-b51135359b81")

ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)
PENPOT_ASSETS.mkdir(parents=True, exist_ok=True)
ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)


def create_fracture_path(start, end, control_points, depth=5, roughness=0.22, seed=42):
    rng = random.Random(seed)
    points = [start] + control_points + [end]
    for d in range(depth):
        new_pts = [points[0]]
        cur_rough = roughness / (1.22 ** d)
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            dx, dy = x2 - x1, y2 - y1
            length = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / length, dx / length
            disp = rng.choice([-1, 1]) * rng.uniform(0.15, 1.0) * cur_rough * length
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


def build_portoro_shading_variant(mode="chiseled", w=1440, h=900):
    """Builds Portoro background with one of 3 shading/lighting systems on secondary cracks.
    mode: 'chiseled' | 'sunken' | 'radiant'
    """
    # 1. Base Geometry (Identical seeds and control points to maintain 100% continuity)
    t0_start = (-30, int(h * 0.15))
    t0_end = (int(w * 0.62), h + 30)
    t0_controls = [
        (int(w * 0.18), int(h * 0.22)),
        (int(w * 0.32), int(h * 0.44)),
        (int(w * 0.46), int(h * 0.70)),
    ]
    t0 = create_fracture_path(t0_start, t0_end, t0_controls, depth=5, roughness=0.22, seed=101)

    t1_a = create_fracture_path((int(w * 0.42), -30), (w + 30, int(h * 0.40)), [
        (int(w * 0.48), int(h * 0.18)),
        (int(w * 0.68), int(h * 0.24)),
        (int(w * 0.86), int(h * 0.34)),
    ], depth=4, roughness=0.20, seed=202)

    t1_b = create_fracture_path(t0[int(len(t0) * 0.62)], (w + 30, int(h * 0.82)), [
        (int(w * 0.65), int(h * 0.70)),
        (int(w * 0.84), int(h * 0.76)),
    ], depth=4, roughness=0.19, seed=303)

    t2_a = create_fracture_path(t0[int(len(t0) * 0.28)], t1_a[int(len(t1_a) * 0.42)], [(int(w * 0.38), int(h * 0.26))], depth=3, roughness=0.22, seed=404)
    t2_b = create_fracture_path(t0[int(len(t0) * 0.52)], (-30, int(h * 0.74)), [(int(w * 0.16), int(h * 0.60))], depth=3, roughness=0.20, seed=505)
    t2_c = create_fracture_path(t1_a[int(len(t1_a) * 0.60)], (int(w * 0.85), -30), [(int(w * 0.80), int(h * 0.10))], depth=3, roughness=0.20, seed=606)
    t2_d = create_fracture_path(t0[int(len(t0) * 0.44)], t1_b[int(len(t1_b) * 0.32)], [(int(w * 0.52), int(h * 0.56))], depth=3, roughness=0.21, seed=707)

    t3_a = create_fracture_path((int(w * 0.12), -30), t0[int(len(t0) * 0.20)], [(int(w * 0.08), int(h * 0.08))], depth=3, roughness=0.22, seed=808)
    t3_b = create_fracture_path(t1_a[int(len(t1_a) * 0.30)], (int(w * 0.56), -30), [(int(w * 0.54), int(h * 0.06))], depth=2, roughness=0.24, seed=909)
    t3_c = create_fracture_path(t2_b[int(len(t2_b) * 0.50)], (int(w * 0.06), h + 30), [(int(w * 0.10), int(h * 0.82))], depth=2, roughness=0.22, seed=110)
    t3_d = create_fracture_path(t1_b[int(len(t1_b) * 0.55)], (int(w * 0.75), h + 30), [(int(w * 0.76), int(h * 0.88))], depth=2, roughness=0.20, seed=120)

    rng = random.Random(1337)
    t4_list = []
    for parent in [t0, t1_a, t1_b, t2_a, t2_b]:
        sub = generate_capillaries(parent, count=12, max_length=95, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        t4_list.extend(sub)

    t5_list = []
    for parent in [t0, t1_a, t1_b, t2_a, t2_b, t2_c, t2_d]:
        threads = generate_capillaries(parent, count=24, max_length=150, w_bounds=w, h_bounds=h, seed=rng.randint(1, 99999))
        t5_list.extend(threads)

    # Tier 0 Polygons
    t0_shadow = generate_rough_ribbon_polygon(t0, lambda t, r: 26.0 + 8.0 * math.sin(t * math.pi * 3.0), offset_fn=lambda t, r: -2.5, seed=11)
    t0_foil = generate_rough_ribbon_polygon(t0, lambda t, r: 22.0 + 7.0 * math.sin(t * math.pi * 3.0), seed=22)
    t0_core = generate_rough_ribbon_polygon(t0, lambda t, r: 13.0 + 4.5 * math.sin(t * math.pi * 3.0), seed=33)
    t0_crest = generate_rough_ribbon_polygon(t0, lambda t, r: 3.5, offset_fn=lambda t, r: 1.2, seed=44)

    # Tier 1 Polygons (Ribbon body, crest, plus explicit shadow bed)
    t1_data = []
    for i, tr in enumerate([t1_a, t1_b]):
        shadow_poly = generate_rough_ribbon_polygon(tr, lambda t, r: 16.0 + 5.0 * math.sin(t * math.pi * 2.5), offset_fn=lambda t, r: -2.0, seed=115 + i)
        body = generate_rough_ribbon_polygon(tr, lambda t, r: 12.0 + 4.0 * math.sin(t * math.pi * 2.5), seed=55 + i)
        crest = generate_rough_ribbon_polygon(tr, lambda t, r: 2.5, offset_fn=lambda t, r: 0.8, seed=65 + i)
        t1_data.append((shadow_poly, body, crest, tr))

    # Tier 2 Polygons (Ribbon body, crest, plus explicit shadow bed)
    t2_data = []
    for i, tr in enumerate([t2_a, t2_b, t2_c, t2_d]):
        shadow_poly = generate_rough_ribbon_polygon(tr, lambda t, r: 9.0 + 3.0 * math.sin(t * math.pi * 2.0), offset_fn=lambda t, r: -1.4, seed=135 + i)
        body = generate_rough_ribbon_polygon(tr, lambda t, r: 6.5 + 2.0 * math.sin(t * math.pi * 2.0), seed=75 + i)
        crest = generate_rough_ribbon_polygon(tr, lambda t, r: 1.8, offset_fn=lambda t, r: 0.6, seed=85 + i)
        t2_data.append((shadow_poly, body, crest, tr))

    # Secondary Crack Groups for Tiers 3 & 4
    tier3_paths = [t3_a, t3_b, t3_c, t3_d]
    secondary_rim_paths = [t1_a, t1_b, t2_a, t2_b, t2_c, t2_d, t3_a, t3_b, t3_c, t3_d]

    # --- Mode-Specific Filter Definitions ---
    if mode == "chiseled":
        mode_filters = f"""
    <!-- MODE 1: CHISELED RELIEF - Directional 45-degree Cast Shadows & Crisp Bevel -->
    <filter id="chiseledDropShadow" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="2.6" dy="3.0" stdDeviation="3.2" flood-color="#000000" flood-opacity="0.94" />
      <feDropShadow dx="-1.2" dy="-1.2" stdDeviation="1.0" flood-color="#fff5cc" flood-opacity="0.30" />
    </filter>
    <filter id="chiseledSecondaryShadow" x="-25%" y="-25%" width="150%" height="150%">
      <feDropShadow dx="1.8" dy="2.2" stdDeviation="2.4" flood-color="#000000" flood-opacity="0.90" />
    </filter>
"""
    elif mode == "sunken":
        mode_filters = f"""
    <!-- MODE 2: SUNKEN CAVITY - Bilateral Ambient Occlusion in Deep Stone V-Groove -->
    <filter id="sunkenOcclusionFilter" x="-30%" y="-30%" width="160%" height="160%">
      <feDropShadow dx="0" dy="0" stdDeviation="2.2" flood-color="#000000" flood-opacity="0.98" />
      <feDropShadow dx="0" dy="0" stdDeviation="4.5" flood-color="#000000" flood-opacity="0.75" />
    </filter>
    <filter id="sunkenSecondaryFilter" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="0" stdDeviation="1.8" flood-color="#000000" flood-opacity="0.95" />
    </filter>
"""
    else:  # 'radiant'
        mode_filters = f"""
    <!-- MODE 3: RADIANT EMISSIVE - Molten Golden Bloom with Grounding Contact Shadow -->
    <filter id="radiantBloomFilter" x="-40%" y="-40%" width="180%" height="180%">
      <!-- Grounding contact shadow directly underneath ribbon -->
      <feDropShadow dx="0" dy="1.5" stdDeviation="1.5" flood-color="#000000" flood-opacity="0.95" result="contactShadow" />
      <!-- Warm golden ambient bloom expanding into obsidian stone -->
      <feGaussianBlur in="SourceAlpha" stdDeviation="5.0" result="bloomBlur" />
      <feFlood flood-color="#ffb834" flood-opacity="0.75" result="amberLight" />
      <feComposite in="amberLight" in2="bloomBlur" operator="in" result="bloomHalo" />
      <!-- Intense hot core highlight -->
      <feMerge>
        <feMergeNode in="bloomHalo" />
        <feMergeNode in="contactShadow" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <filter id="radiantSecondaryFilter" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="3.0" result="subBloom" />
      <feFlood flood-color="#f5ba42" flood-opacity="0.65" result="subColor" />
      <feComposite in="subColor" in2="subBloom" operator="in" result="subHalo" />
      <feDropShadow dx="0" dy="1.0" stdDeviation="1.2" flood-color="#000000" flood-opacity="0.90" result="subShadow" />
      <feMerge>
        <feMergeNode in="subHalo" />
        <feMergeNode in="subShadow" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <!-- 1. ROCK ROUGHNESS FILTER -->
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

{mode_filters}

    <!-- 3. STONE MARBLING NOISE FILTERS -->
    <filter id="portoroStoneNoise" x="0" y="0" width="{w}" height="{h}" filterUnits="userSpaceOnUse">
      <feTurbulence type="fractalNoise" baseFrequency="0.005 0.008" numOctaves="5" seed="555" result="noise" />
      <feColorMatrix type="matrix" values="
        0.18 0 0 0 0.05
        0 0.20 0 0 0.06
        0 0 0.24 0 0.07
        0 0 0 0.90 0" in="noise" result="slateCloud" />
      <feBlend mode="screen" in="SourceGraphic" in2="slateCloud" />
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

    <!-- 5. STONE SECTOR LIGHTING -->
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
  </defs>

  <!-- 1. BASE STONE LAYER -->
  <rect width="{w}" height="{h}" fill="url(#portoroStoneBase)" filter="url(#portoroStoneNoise)" />

  <!-- 2. SECTOR LIGHTING -->
  <g id="sector-lighting">
    <rect width="{w}" height="{h}" fill="url(#sectorLightA)" />
    <rect width="{w}" height="{h}" fill="url(#sectorLightB)" />
    <rect width="{w}" height="{h}" fill="url(#sectorLightC)" />
    <rect width="{w}" height="{h}" fill="url(#sectorLightD)" />
  </g>
"""

    # --- Mode-Specific Secondary Crack Shading & Lighting Implementations ---

    if mode == "chiseled":
        # 1. Directional Stone Lip Bevel Lighting (Sunlit top-left edge of fractures)
        svg += f"""
  <!-- 3. STONE RIM EDGE LIGHTING (Directional Chiseled Sunward Bevel) -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <!-- Master Seam Rim Highlight -->
    <path d="{points_to_d(t0)}" stroke="#4a586d" stroke-width="2.2" transform="translate(1.5, -1.5)" opacity="0.45" />
    <!-- Secondary Arteries & Fissures Razor Sunlit Lip (top-left offset) -->
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#fff4c2" stroke-width="1.3" transform="translate(-1.2, -1.4)" opacity="0.65" />' for rp in secondary_rim_paths)}
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#4a586d" stroke-width="2.4" transform="translate(1.6, 1.8)" opacity="0.40" />' for rp in secondary_rim_paths)}
  </g>

  <!-- 4. TIER 5: CAPILLARY HAIRLINES -->
  <g id="tier-5-capillaries" fill="none" stroke="#dcb75e" opacity="0.38" stroke-width="0.75" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(cap)}" />' for cap in t5_list)}
  </g>

  <!-- 5. TIER 4: MICRO-CRACKS (With directional cast shadow & crisp highlight) -->
  <g id="tier-4-microcracks" fill="none" stroke-linecap="round">
    <!-- Micro-crack directional cast shadow -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#000000" stroke-width="2.6" transform="translate(1.2, 1.4)" opacity="0.75" />' for mc in t4_list)}
    <!-- Micro-crack gold body -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#e8c35d" stroke-width="1.4" opacity="0.85" />' for mc in t4_list)}
    <!-- Micro-crack sunlit rim crest -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#fffce8" stroke-width="0.7" transform="translate(-0.6, -0.6)" opacity="0.90" />' for mc in t4_list)}
  </g>

  <!-- 6. TIER 3: MINOR FRACTURES (Chiseled Relief Shading & Lighting) -->
  <g id="tier-3-minor" fill="none" stroke-linecap="round" filter="url(#chiseledSecondaryShadow)">
    {''.join(f'''
    <!-- Leeward Crevice Shadow -->
    <path d="{points_to_d(p)}" stroke="#010204" stroke-width="5.5" transform="translate(1.5, 1.8)" opacity="0.90" />
    <!-- Deep Gold Foil Base -->
    <path d="{points_to_d(p)}" stroke="url(#goldDeepBase)" stroke-width="4.0" />
    <!-- Jagged Body Shimmer -->
    <path d="{points_to_d(p)}" stroke="url(#goldBodyShimmer)" stroke-width="2.6" filter="url(#rockRoughnessFilter)" />
    <!-- Sunlit Specular Ridge Crest -->
    <path d="{points_to_d(p)}" stroke="url(#goldSpecularCrest)" stroke-width="1.1" transform="translate(-0.5, -0.6)" />
    ''' for p in tier3_paths)}
  </g>

  <!-- 7. TIER 2: MEDIUM FISSURES (Chiseled Relief with Asymmetric Ribbon Shadow) -->
  <g id="tier-2-medium">
    {''.join(f'''
    <!-- Directional Cast Crevice Shadow Poly -->
    <path d="{shadow}" fill="#010204" opacity="0.92" filter="url(#chiseledSecondaryShadow)" transform="translate(2.0, 2.4)" />
    <!-- Gold Ribbon Base -->
    <path d="{body}" fill="url(#goldDeepBase)" />
    <!-- Jagged Gold Foil Shimmer with Rock Displacement -->
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- Offset Specular Sunlit Ridge -->
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.95" transform="translate(-0.6, -0.8)" />
    ''' for shadow, body, crest, _ in t2_data)}
  </g>

  <!-- 8. TIER 1: MAJOR ARTERIES (Chiseled Relief with Heavy Directional Trench) -->
  <g id="tier-1-major">
    {''.join(f'''
    <!-- Deep Leeward Trench Cast Shadow -->
    <path d="{shadow}" fill="#010204" opacity="0.95" filter="url(#chiseledDropShadow)" transform="translate(2.4, 2.8)" />
    <!-- Gold Base -->
    <path d="{body}" fill="url(#goldDeepBase)" />
    <!-- Granular Chipped Foil Body -->
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- Sunlit Specular Crest -->
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.98" transform="translate(-0.8, -1.0)" />
    ''' for shadow, body, crest, _ in t1_data)}
  </g>
"""

    elif mode == "sunken":
        # 2. Symmetrical Inset Cavity / Ambient Occlusion (Recessed deep inside V-grooves)
        svg += f"""
  <!-- 3. STONE RIM EDGE LIGHTING (Bilateral Ambient Lip Highlights) -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="{points_to_d(t0)}" stroke="#4a586d" stroke-width="2.2" transform="translate(1.5, -1.5)" opacity="0.45" />
    <!-- Symmetrical stone lip sheen hugging both sides of fractures -->
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#4a586d" stroke-width="2.2" transform="translate(-1.0, -1.0)" opacity="0.35" />' for rp in secondary_rim_paths)}
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#3a485a" stroke-width="2.2" transform="translate(1.0, 1.0)" opacity="0.35" />' for rp in secondary_rim_paths)}
  </g>

  <!-- 4. TIER 5: CAPILLARY HAIRLINES -->
  <g id="tier-5-capillaries" fill="none" stroke="#dcb75e" opacity="0.38" stroke-width="0.75" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(cap)}" />' for cap in t5_list)}
  </g>

  <!-- 5. TIER 4: MICRO-CRACKS (Recessed inside dark mineral crevices) -->
  <g id="tier-4-microcracks" fill="none" stroke-linecap="round">
    <!-- Bilateral crevice bedding -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#020305" stroke-width="3.2" opacity="0.90" filter="url(#sunkenSecondaryFilter)" />' for mc in t4_list)}
    <!-- Micro-crack core gold -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#e8c35d" stroke-width="1.3" opacity="0.80" />' for mc in t4_list)}
    <!-- Central hairline specular spine -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#fffce8" stroke-width="0.6" opacity="0.85" />' for mc in t4_list)}
  </g>

  <!-- 6. TIER 3: MINOR FRACTURES (Deep Inset Cavity Occlusion) -->
  <g id="tier-3-minor" fill="none" stroke-linecap="round">
    {''.join(f'''
    <!-- Symmetrical Ambient Occlusion Cavity Bedding -->
    <path d="{points_to_d(p)}" stroke="#000000" stroke-width="6.8" opacity="0.96" filter="url(#sunkenSecondaryFilter)" />
    <!-- Deep Sunken Bed -->
    <path d="{points_to_d(p)}" stroke="url(#goldDeepBase)" stroke-width="3.8" />
    <!-- Jagged Body -->
    <path d="{points_to_d(p)}" stroke="url(#goldBodyShimmer)" stroke-width="2.2" filter="url(#rockRoughnessFilter)" />
    <!-- Deep Central Specular Spine -->
    <path d="{points_to_d(p)}" stroke="url(#goldSpecularCrest)" stroke-width="0.9" opacity="0.95" />
    ''' for p in tier3_paths)}
  </g>

  <!-- 7. TIER 2: MEDIUM FISSURES (Dual-Lip Sunken Trench Occlusion) -->
  <g id="tier-2-medium">
    {''.join(f'''
    <!-- Dual-Lip Symmetrical Ambient Occlusion Bed -->
    <path d="{shadow}" fill="#000000" opacity="0.96" filter="url(#sunkenSecondaryFilter)" />
    <!-- Base Gold Foil -->
    <path d="{body}" fill="url(#goldDeepBase)" />
    <!-- Body with Erosion Roughness -->
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- Deep Geometric Centerline Specular -->
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.92" />
    ''' for shadow, body, crest, _ in t2_data)}
  </g>

  <!-- 8. TIER 1: MAJOR ARTERIES (Profound Sunken Cavity Occlusion) -->
  <g id="tier-1-major">
    {''.join(f'''
    <!-- Broad Ambient Occlusion Cavity Trench -->
    <path d="{shadow}" fill="#000000" opacity="0.98" filter="url(#sunkenOcclusionFilter)" />
    <!-- Base Gold Ribbon -->
    <path d="{body}" fill="url(#goldDeepBase)" />
    <!-- Chipped Stone Foil Core -->
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- Deep Sunken Specular Crest -->
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.95" />
    ''' for shadow, body, crest, _ in t1_data)}
  </g>
"""

    else:  # 'radiant'
        # 3. Radiant Emissive Kintsugi / Golden Bloom (Warm glowing molten gold)
        svg += f"""
  <!-- 3. STONE RIM EDGE LIGHTING (Illuminated by Radiant Core) -->
  <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="{points_to_d(t0)}" stroke="#4a586d" stroke-width="2.2" transform="translate(1.5, -1.5)" opacity="0.45" />
    <!-- Warm amber contact illumination along stone fracture edges -->
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#e8a838" stroke-width="2.5" opacity="0.25" filter="blur(3px)" />' for rp in secondary_rim_paths)}
    {''.join(f'<path d="{points_to_d(rp)}" stroke="#fff4c2" stroke-width="1.0" transform="translate(-1.0, -1.0)" opacity="0.55" />' for rp in secondary_rim_paths)}
  </g>

  <!-- 4. TIER 5: CAPILLARY HAIRLINES (Warm golden filament web) -->
  <g id="tier-5-capillaries" fill="none" stroke="#f6c860" opacity="0.48" stroke-width="0.80" stroke-linecap="round">
    {''.join(f'<path d="{points_to_d(cap)}" />' for cap in t5_list)}
  </g>

  <!-- 5. TIER 4: MICRO-CRACKS (Golden emissive micro-channels) -->
  <g id="tier-4-microcracks" fill="none" stroke-linecap="round">
    <!-- Grounding contact line -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#000000" stroke-width="2.4" opacity="0.80" />' for mc in t4_list)}
    <!-- Glowing amber micro-halo -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#f5ba42" stroke-width="3.2" opacity="0.40" filter="blur(2px)" />' for mc in t4_list)}
    <!-- Molten Gold Body -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#ffda73" stroke-width="1.5" opacity="0.95" />' for mc in t4_list)}
    <!-- Hot Specular Core -->
    {''.join(f'<path d="{points_to_d(mc)}" stroke="#ffffff" stroke-width="0.7" opacity="0.95" />' for mc in t4_list)}
  </g>

  <!-- 6. TIER 3: MINOR FRACTURES (Radiant Golden Bloom with Contact Shadow) -->
  <g id="tier-3-minor" fill="none" stroke-linecap="round" filter="url(#radiantSecondaryFilter)">
    {''.join(f'''
    <!-- Sharp Black Grounding Line directly beneath core -->
    <path d="{points_to_d(p)}" stroke="#000000" stroke-width="5.0" opacity="0.92" />
    <!-- Deep Molten Base -->
    <path d="{points_to_d(p)}" stroke="url(#goldDeepBase)" stroke-width="3.8" />
    <!-- Incandescent Body -->
    <path d="{points_to_d(p)}" stroke="url(#goldBodyShimmer)" stroke-width="2.4" filter="url(#rockRoughnessFilter)" />
    <!-- White-Hot Specular Apex -->
    <path d="{points_to_d(p)}" stroke="url(#goldSpecularCrest)" stroke-width="1.0" />
    ''' for p in tier3_paths)}
  </g>

  <!-- 7. TIER 2: MEDIUM FISSURES (Radiant Emissive Bloom) -->
  <g id="tier-2-medium" filter="url(#radiantSecondaryFilter)">
    {''.join(f'''
    <!-- Contact Occlusion directly grounding the molten flow -->
    <path d="{shadow}" fill="#000000" opacity="0.95" />
    <!-- Gold Ribbon Base -->
    <path d="{body}" fill="url(#goldDeepBase)" />
    <!-- Radiant Molten Body -->
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- Intense Specular Crest -->
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="0.98" />
    ''' for shadow, body, crest, _ in t2_data)}
  </g>

  <!-- 8. TIER 1: MAJOR ARTERIES (Intense Molten Golden Bloom with Grounding Base) -->
  <g id="tier-1-major" filter="url(#radiantBloomFilter)">
    {''.join(f'''
    <!-- Deep Grounding Shadow -->
    <path d="{shadow}" fill="#000000" opacity="0.95" />
    <!-- Base Gold Ribbon -->
    <path d="{body}" fill="url(#goldDeepBase)" />
    <!-- Radiant Body -->
    <path d="{body}" fill="url(#goldBodyShimmer)" filter="url(#rockRoughnessFilter)" />
    <!-- White-Hot Specular Crest -->
    <path d="{crest}" fill="url(#goldSpecularCrest)" opacity="1.0" />
    ''' for shadow, body, crest, _ in t1_data)}
  </g>
"""

    # 9. TIER 0: MASTER SEAM (Identical across all variants)
    svg += f"""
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


def main():
    variants = [
        ("chiseled", "bg-black-portoro-chiseled.svg", "bg-black-portoro-chiseled.png"),
        ("sunken", "bg-black-portoro-sunken.svg", "bg-black-portoro-sunken.png"),
        ("radiant", "bg-black-portoro-radiant.svg", "bg-black-portoro-radiant.png"),
    ]

    print("Generating 3 distinct shading & lighting variants for secondary cracks...")
    for mode, svg_name, png_name in variants:
        svg_content = build_portoro_shading_variant(mode=mode)
        svg_path = ASSETS_DIR / svg_name
        svg_path.write_text(svg_content, encoding="utf-8")
        (PENPOT_ASSETS / svg_name).write_text(svg_content, encoding="utf-8")
        print(f"  [+] Wrote {svg_name} ({mode})")

    # Set 'chiseled' as current default for bg-black-portoro-gold.svg (or whichever is preferred)
    default_svg = build_portoro_shading_variant(mode="chiseled")
    (ASSETS_DIR / "bg-black-portoro-gold.svg").write_text(default_svg, encoding="utf-8")
    (PENPOT_ASSETS / "bg-black-portoro-gold.svg").write_text(default_svg, encoding="utf-8")
    print("  [+] Synchronized bg-black-portoro-gold.svg with enhanced secondary shading")

    # Render PNGs via Chromium Playwright
    print("\nRendering high-res PNG previews with Chromium Playwright...")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 900})

        for mode, svg_name, png_name in variants:
            svg_file = ASSETS_DIR / svg_name
            png_file = PREVIEWS_DIR / png_name
            page.goto(svg_file.as_uri())
            page.screenshot(path=str(png_file))
            print(f"  [x] Rendered {png_name}")

            # Also copy to artifacts directory for user presentation
            artifact_png = ARTIFACTS_DIR / png_name
            artifact_png.write_bytes(png_file.read_bytes())

        # Render default bg-black-portoro-gold.png
        page.goto((ASSETS_DIR / "bg-black-portoro-gold.svg").as_uri())
        page.screenshot(path=str(PREVIEWS_DIR / "bg-black-portoro-gold.png"))
        (ARTIFACTS_DIR / "bg-black-portoro-gold.png").write_bytes((PREVIEWS_DIR / "bg-black-portoro-gold.png").read_bytes())
        print("  [x] Rendered bg-black-portoro-gold.png")

        browser.close()

    print("\nAll 3 variants generated and rendered successfully!")


if __name__ == "__main__":
    main()
