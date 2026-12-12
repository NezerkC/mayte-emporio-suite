import os
import json
import random
import shutil
from playwright.sync_api import sync_playwright

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DESIGN_DIR = os.path.join(ROOT, "design")
ASSETS_DIR = os.path.join(DESIGN_DIR, "assets")
LANDING_DIR = os.path.join(DESIGN_DIR, "landing")
PREVIEWS_DIR = os.path.join(DESIGN_DIR, "previews")
TOKENS_DIR = os.path.join(DESIGN_DIR, "tokens")
ARTIFACT_DIR = r"C:\Users\lolpl\.gemini\antigravity\brain\a19c704d-add1-4a67-93e1-b51135359b81"

os.makedirs(ASSETS_DIR, exist_ok=True)
os.makedirs(LANDING_DIR, exist_ok=True)
os.makedirs(PREVIEWS_DIR, exist_ok=True)
os.makedirs(TOKENS_DIR, exist_ok=True)


def generate_mayte_svg():
    rng = random.Random(20261106)
    w, h = 1920, 1200
    elements = []

    defs = """
    <defs>
      <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#170826"/>
        <stop offset="48%" stop-color="#2A0F42"/>
        <stop offset="100%" stop-color="#3E1038"/>
      </linearGradient>
      <radialGradient id="glowPink" cx="78%" cy="20%" r="55%">
        <stop offset="0%" stop-color="#EC4899" stop-opacity="0.28"/>
        <stop offset="50%" stop-color="#A855F7" stop-opacity="0.12"/>
        <stop offset="100%" stop-color="#170826" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="glowViolet" cx="18%" cy="78%" r="60%">
        <stop offset="0%" stop-color="#C084FC" stop-opacity="0.26"/>
        <stop offset="55%" stop-color="#F472B6" stop-opacity="0.10"/>
        <stop offset="100%" stop-color="#170826" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="pinkRose" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" stop-color="#FBCFE8"/>
        <stop offset="45%" stop-color="#F472B6"/>
        <stop offset="100%" stop-color="#C084FC"/>
      </linearGradient>
      <linearGradient id="lavenderGlow" x1="0%" y1="100%" x2="100%" y2="0%">
        <stop offset="0%" stop-color="#A855F7"/>
        <stop offset="50%" stop-color="#E879F9"/>
        <stop offset="100%" stop-color="#FBCFE8"/>
      </linearGradient>

      <!-- Detailed Butterfly Vector Symbol -->
      <g id="icon-butterfly">
        <path d="M 0,-4 C -12,-28 -42,-36 -46,-14 C -48,2 -24,10 -2,2 Z" fill="url(#pinkRose)" fill-opacity="0.34" stroke="url(#pinkRose)" stroke-width="2.0"/>
        <path d="M 0,-4 C 12,-28 42,-36 46,-14 C 48,2 24,10 2,2 Z" fill="url(#pinkRose)" fill-opacity="0.34" stroke="url(#pinkRose)" stroke-width="2.0"/>
        <path d="M -6,-6 C -16,-20 -32,-24 -35,-12 C -36,-3 -18,3 -5,0" fill="none" stroke="#FBCFE8" stroke-width="1.2" stroke-opacity="0.75"/>
        <path d="M 6,-6 C 16,-20 32,-24 35,-12 C 36,-3 18,3 5,0" fill="none" stroke="#FBCFE8" stroke-width="1.2" stroke-opacity="0.75"/>
        <path d="M -2,2 C -22,8 -34,26 -22,36 C -12,42 -4,26 0,8 Z" fill="url(#lavenderGlow)" fill-opacity="0.30" stroke="url(#lavenderGlow)" stroke-width="1.8"/>
        <path d="M 2,2 C 22,8 34,26 22,36 C 12,42 4,26 0,8 Z" fill="url(#lavenderGlow)" fill-opacity="0.30" stroke="url(#lavenderGlow)" stroke-width="1.8"/>
        <line x1="0" y1="-12" x2="0" y2="16" stroke="#FBCFE8" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M 0,-11 Q -6,-22 -13,-24" fill="none" stroke="#F9A8D4" stroke-width="1.4" stroke-linecap="round"/>
        <path d="M 0,-11 Q 6,-22 13,-24" fill="none" stroke="#F9A8D4" stroke-width="1.4" stroke-linecap="round"/>
        <circle cx="-13" cy="-24" r="1.8" fill="#FBCFE8"/>
        <circle cx="13" cy="-24" r="1.8" fill="#FBCFE8"/>
      </g>

      <!-- Heart Vector Symbol -->
      <g id="icon-heart">
        <path d="M 0,12 C -2,10 -24,-4 -24,-16 C -24,-25 -16,-30 -9,-30 C -4,-30 0,-26 0,-21 C 0,-26 4,-30 9,-30 C 16,-30 24,-25 24,-16 C 24,-4 2,10 0,12 Z"
              fill="url(#pinkRose)" fill-opacity="0.28" stroke="url(#pinkRose)" stroke-width="2.0" stroke-linejoin="round"/>
        <path d="M -15,-18 C -15,-22 -11,-24 -8,-24" fill="none" stroke="#FBCFE8" stroke-width="1.5" stroke-linecap="round" stroke-opacity="0.8"/>
      </g>

      <!-- Double Outlined Heart -->
      <g id="icon-heart-double">
        <path d="M 0,16 C -3,13 -30,-5 -30,-20 C -30,-31 -20,-37 -11,-37 C -5,-37 0,-32 0,-26 C 0,-32 5,-37 11,-37 C 20,-37 30,-31 30,-20 C 30,-5 3,13 0,16 Z"
              fill="none" stroke="url(#lavenderGlow)" stroke-width="1.6" stroke-dasharray="4 2"/>
        <path d="M 0,9 C -2,7 -19,-3 -19,-13 C -19,-20 -13,-24 -7,-24 C -3,-24 0,-21 0,-17 C 0,-21 3,-24 7,-24 C 13,-24 19,-20 19,-13 C 19,-3 2,7 0,9 Z"
              fill="url(#pinkRose)" fill-opacity="0.32" stroke="#F9A8D4" stroke-width="1.6"/>
      </g>

      <!-- 4-Point Feminine Sparkle -->
      <g id="icon-sparkle">
        <path d="M 0,-18 Q 2,-2 18,0 Q 2,2 0,18 Q -2,2 -18,0 Q -2,-2 0,-18 Z"
              fill="#FBCFE8" fill-opacity="0.65" stroke="#F472B6" stroke-width="1.1"/>
        <circle cx="0" cy="0" r="2.4" fill="#FFFFFF"/>
      </g>

      <!-- 5-Petal Sakura / Blossom Icon -->
      <g id="icon-blossom">
        <g fill="url(#pinkRose)" fill-opacity="0.26" stroke="#F9A8D4" stroke-width="1.4">
          <path d="M 0,0 C -7,-10 -10,-22 0,-26 C 10,-22 7,-10 0,0 Z"/>
          <path d="M 0,0 C -7,-10 -10,-22 0,-26 C 10,-22 7,-10 0,0 Z" transform="rotate(72)"/>
          <path d="M 0,0 C -7,-10 -10,-22 0,-26 C 10,-22 7,-10 0,0 Z" transform="rotate(144)"/>
          <path d="M 0,0 C -7,-10 -10,-22 0,-26 C 10,-22 7,-10 0,0 Z" transform="rotate(216)"/>
          <path d="M 0,0 C -7,-10 -10,-22 0,-26 C 10,-22 7,-10 0,0 Z" transform="rotate(288)"/>
        </g>
        <circle cx="0" cy="0" r="3.8" fill="#FBCFE8" fill-opacity="0.85"/>
      </g>
    </defs>
    """

    waves = []
    for i in range(7):
        y0 = 110 + i * 175
        y1 = y0 + rng.randint(-110, 110)
        y2 = y0 + rng.randint(-110, 110)
        y3 = y0 + rng.randint(-80, 80)
        stroke = "#F472B6" if i % 2 == 0 else "#C084FC"
        op = round(rng.uniform(0.16, 0.28), 2)
        waves.append(
            f'<path d="M -50,{y0} C 550,{y1} 1250,{y2} 1970,{y3}" fill="none" stroke="{stroke}" stroke-width="1.6" stroke-dasharray="8 6" stroke-opacity="{op}"/>'
        )

    cols, rows = 11, 7
    cell_w = w / cols
    cell_h = h / rows

    icon_pool = [
        ("icon-butterfly", 1.22),
        ("icon-heart", 1.00),
        ("icon-butterfly", 0.92),
        ("icon-heart-double", 0.95),
        ("icon-blossom", 1.00),
        ("icon-sparkle", 0.85),
    ]

    for r in range(rows):
        for c in range(cols):
            cx = c * cell_w + rng.uniform(0.16, 0.84) * cell_w
            cy = r * cell_h + rng.uniform(0.16, 0.84) * cell_h
            icon_id, base_scale = icon_pool[(r * cols + c) % len(icon_pool)]
            scale = round(base_scale * rng.uniform(0.72, 1.35), 2)
            rot = rng.randint(-36, 36)
            op = round(rng.uniform(0.42, 0.82), 2)
            elements.append(
                f'<use href="#{icon_id}" transform="translate({cx:.1f},{cy:.1f}) rotate({rot}) scale({scale})" opacity="{op}"/>'
            )

            sx = cx + rng.uniform(-60, 60)
            sy = cy + rng.uniform(-50, 50)
            sub_id = "icon-sparkle" if (r + c) % 2 == 0 else "icon-heart"
            sub_scale = round(rng.uniform(0.38, 0.58), 2)
            sub_rot = rng.randint(-25, 25)
            sub_op = round(rng.uniform(0.35, 0.65), 2)
            elements.append(
                f'<use href="#{sub_id}" transform="translate({sx:.1f},{sy:.1f}) rotate({sub_rot}) scale({sub_scale})" opacity="{sub_op}"/>'
            )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%">
      {defs}
      <rect width="{w}" height="{h}" fill="url(#bgGrad)"/>
      <rect width="{w}" height="{h}" fill="url(#glowPink)"/>
      <rect width="{w}" height="{h}" fill="url(#glowViolet)"/>
      <g id="silk-waves">
        {"".join(waves)}
      </g>
      <g id="feminine-pattern">
        {"".join(elements)}
      </g>
    </svg>"""

    svg_path = os.path.join(ASSETS_DIR, "bg-mayte-butterflies-hearts.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg)
    return svg_path


def build_tokens_css():
    css = """:root {
  /* === CARLITOS EMPORIO: Nero Portoro Black Marble & 24K Gold Kintsugi === */
  --carlitos-bg-950: #0F1115;
  --carlitos-surface-900: #131210;
  --carlitos-surface-800: #26231B;
  --carlitos-border-700: #303031;
  --carlitos-gold-deep: #594116;
  --carlitos-gold-base: #AD7B1A;
  --carlitos-gold-mid: #AE864C;
  --carlitos-gold-highlight: #E7AF21;
  --carlitos-gold-specular: #EBCD80;
  --carlitos-text-primary: #F5F2EB;
  --carlitos-text-muted: #A8A296;

  /* === MAYTE EMPORIO: Velvet Plum, Rose Pink & Lavender SVG Butterflies/Hearts === */
  --mayte-bg-950: #170826;
  --mayte-surface-900: #240D3A;
  --mayte-surface-800: #351452;
  --mayte-border-700: #58217A;
  --mayte-pink-deep: #9D174D;
  --mayte-pink-base: #EC4899;
  --mayte-pink-highlight: #F472B6;
  --mayte-pink-specular: #FBCFE8;
  --mayte-purple-accent: #C084FC;
  --mayte-text-primary: #FDF2F8;
  --mayte-text-muted: #E9D5FF;

  /* === SHARED STATUS SEMAPHORE (Phase 1 Showcase) === */
  --status-in-stock: #10B981;
  --status-low-stock: #D97706;
  --status-out-of-stock: #EF4444;
}
"""
    css_path = os.path.join(TOKENS_DIR, "tokens.css")
    with open(css_path, "w", encoding="utf-8") as f:
        f.write(css)
    return css_path


def generate_html_page(default_brand="carlitos", filename="index.html"):
    with open(os.path.join(LANDING_DIR, "catalog-data.json"), "r", encoding="utf-8") as f:
        catalog_json_str = f.read()

    product_images = {
        "MYT-TH500-BK": "https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=600&q=80",
        "MYT-LP-SUN01": "https://images.unsplash.com/photo-1513506003901-1e6a229e2d15?auto=format&fit=crop&w=600&q=80",
        "MYT-ORG-ACR36": "https://images.unsplash.com/photo-1596462502278-27bfdc403348?auto=format&fit=crop&w=600&q=80",
        "MYT-EL-LINT9": "https://images.unsplash.com/photo-1584917865442-de89df76afd3?auto=format&fit=crop&w=600&q=80",
        "MYT-HM-HUM40": "https://images.unsplash.com/photo-1585771724684-38269d6639fd?auto=format&fit=crop&w=600&q=80",
        "MYT-KT-SEAL2": "https://images.unsplash.com/photo-1556911220-e15b29be8c8f?auto=format&fit=crop&w=600&q=80",
        "MYT-OR-SHOE6": "https://images.unsplash.com/photo-1595341888016-a392ef81b7de?auto=format&fit=crop&w=600&q=80",
        "MYT-EL-BLND8": "https://images.unsplash.com/photo-1570222094114-d054a817e56b?auto=format&fit=crop&w=600&q=80",
    }

    html = f"""<!DOCTYPE html>
<html lang="es" data-brand="{default_brand}">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Vitrina Digital Fase 1 — Stock, Precios y Ofertas | Carlitos Emporio & Mayte Emporio</title>
  <link rel="preconnect" href="https://fonts.googleapis.com"/>
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin/>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap" rel="stylesheet"/>
  <link rel="stylesheet" href="../tokens/tokens.css"/>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    * {{ box-sizing: border-box; }}
    body {{
      font-family: 'Inter', system-ui, sans-serif;
      margin: 0;
      min-height: 100vh;
      transition: background-color 0.25s ease, color 0.25s ease;
    }}
    h1, h2, h3, .font-display {{
      font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
    }}

    /* ==========================================================================
       BRAND 1: CARLITOS EMPORIO (Nero Portoro Black Marble & 24K Gold Kintsugi)
       ========================================================================== */
    html[data-brand="carlitos"] body {{
      background-color: #0F1115;
      color: #F5F2EB;
      background-image:
        linear-gradient(180deg, rgba(15, 17, 21, 0.72) 0%, rgba(19, 18, 16, 0.84) 50%, rgba(15, 17, 21, 0.92) 100%),
        url('../references/web-marble/black-marble-gold-ref-3.jpg');
      background-size: cover;
      background-position: center top;
      background-attachment: fixed;
    }}
    html[data-brand="carlitos"] .brand-header {{
      background: rgba(15, 17, 21, 0.90);
      border-bottom: 1px solid rgba(231, 175, 33, 0.35);
    }}
    html[data-brand="carlitos"] .offers-banner {{
      background-color: #131210;
      background-image:
        linear-gradient(135deg, rgba(15, 17, 21, 0.78) 0%, rgba(19, 18, 16, 0.85) 60%, rgba(38, 35, 27, 0.82) 100%),
        url('../references/web-marble/black-marble-gold-ref-6.jpg');
      background-size: cover;
      background-position: center;
      border: 1.5px solid rgba(231, 175, 33, 0.65);
      box-shadow: 0 18px 45px rgba(0, 0, 0, 0.65), 0 0 28px rgba(231, 175, 33, 0.14);
    }}
    html[data-brand="carlitos"] .product-card {{
      background-color: #131210;
      background-image:
        linear-gradient(160deg, rgba(19, 18, 16, 0.86) 0%, rgba(15, 17, 21, 0.94) 100%),
        url('../references/web-marble/black-marble-gold-ref-2.jpg');
      background-size: cover;
      background-position: center;
      border: 1px solid rgba(173, 123, 26, 0.42);
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.55);
    }}
    html[data-brand="carlitos"] .wholesale-box {{
      background: linear-gradient(135deg, rgba(89, 65, 22, 0.38) 0%, rgba(19, 18, 16, 0.92) 100%);
      border: 1.5px solid #E7AF21;
      box-shadow: 0 0 18px rgba(231, 175, 33, 0.18), inset 0 1px 0 rgba(235, 205, 128, 0.35);
    }}
    html[data-brand="carlitos"] .accent-gradient-text {{
      background: linear-gradient(135deg, #EBCD80 0%, #E7AF21 55%, #AD7B1A 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}
    html[data-brand="carlitos"] .offer-pill {{
      background: linear-gradient(135deg, #E7AF21 0%, #EBCD80 50%, #AD7B1A 100%);
      color: #0F1115;
    }}
    html[data-brand="carlitos"] .accent-price {{
      color: #EBCD80;
    }}
    html[data-brand="carlitos"] .muted-text {{
      color: #A8A296;
    }}
    html[data-brand="carlitos"] .retail-row {{
      background: rgba(38, 35, 27, 0.55);
      border: 1px solid rgba(173, 123, 26, 0.28);
    }}
    html[data-brand="carlitos"] .filter-btn-active {{
      background: linear-gradient(135deg, #E7AF21 0%, #AD7B1A 100%);
      color: #0F1115;
      border-color: #EBCD80;
    }}
    html[data-brand="carlitos"] .filter-btn-idle {{
      background: rgba(25, 24, 21, 0.85);
      color: #F5F2EB;
      border: 1px solid rgba(173, 123, 26, 0.35);
    }}

    /* ==========================================================================
       BRAND 2: MAYTE EMPORIO (Purple & Rose-Pink with SVG Butterflies & Hearts)
       ========================================================================== */
    html[data-brand="mayte"] body {{
      background-color: #170826;
      color: #FDF2F8;
      background-image: url('../assets/bg-mayte-butterflies-hearts.svg');
      background-size: 960px auto;
      background-repeat: repeat;
      background-attachment: fixed;
    }}
    html[data-brand="mayte"] .brand-header {{
      background: rgba(23, 8, 38, 0.88);
      border-bottom: 1px solid rgba(244, 114, 182, 0.45);
    }}
    html[data-brand="mayte"] .offers-banner {{
      background-color: #240D3A;
      background-image:
        linear-gradient(135deg, rgba(36, 13, 58, 0.82) 0%, rgba(62, 16, 56, 0.84) 60%, rgba(88, 28, 135, 0.82) 100%),
        url('../assets/bg-mayte-butterflies-hearts.svg');
      background-size: 720px auto;
      border: 1.5px solid rgba(244, 114, 182, 0.78);
      box-shadow: 0 18px 45px rgba(17, 5, 28, 0.72), 0 0 30px rgba(236, 72, 153, 0.24);
    }}
    html[data-brand="mayte"] .product-card {{
      background-color: #240D3A;
      background-image:
        linear-gradient(160deg, rgba(36, 13, 58, 0.86) 0%, rgba(28, 9, 46, 0.92) 100%),
        url('../assets/bg-mayte-butterflies-hearts.svg');
      background-size: 540px auto;
      border: 1px solid rgba(244, 114, 182, 0.45);
      box-shadow: 0 12px 30px rgba(14, 4, 24, 0.62);
    }}
    html[data-brand="mayte"] .wholesale-box {{
      background: linear-gradient(135deg, rgba(157, 23, 77, 0.45) 0%, rgba(88, 28, 135, 0.55) 100%);
      border: 1.5px solid #F472B6;
      box-shadow: 0 0 20px rgba(244, 114, 182, 0.25), inset 0 1px 0 rgba(251, 207, 232, 0.4);
    }}
    html[data-brand="mayte"] .accent-gradient-text {{
      background: linear-gradient(135deg, #FBCFE8 0%, #F472B6 50%, #C084FC 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}
    html[data-brand="mayte"] .offer-pill {{
      background: linear-gradient(135deg, #EC4899 0%, #F472B6 50%, #A855F7 100%);
      color: #FFFFFF;
    }}
    html[data-brand="mayte"] .accent-price {{
      color: #FBCFE8;
    }}
    html[data-brand="mayte"] .muted-text {{
      color: #E9D5FF;
    }}
    html[data-brand="mayte"] .retail-row {{
      background: rgba(53, 20, 82, 0.60);
      border: 1px solid rgba(192, 132, 252, 0.35);
    }}
    html[data-brand="mayte"] .filter-btn-active {{
      background: linear-gradient(135deg, #EC4899 0%, #A855F7 100%);
      color: #FFFFFF;
      border-color: #FBCFE8;
    }}
    html[data-brand="mayte"] .filter-btn-idle {{
      background: rgba(36, 13, 58, 0.85);
      color: #FDF2F8;
      border: 1px solid rgba(244, 114, 182, 0.38);
    }}
  </style>
</head>
<body>
  <!-- ================= TOP SHOWCASE HEADER (Phase 1: Read-Only Stock, Prices & Offers) ================= -->
  <header class="brand-header sticky top-0 z-50 backdrop-blur-xl">
    <div class="max-w-7xl mx-auto px-4 lg:px-8 py-3.5 flex flex-wrap items-center justify-between gap-4">
      <!-- Brand Identity -->
      <div class="flex items-center gap-3">
        <div id="brand-icon-box" class="w-10 h-10 rounded-xl flex items-center justify-center border border-amber-400/50 bg-black/40">
          <!-- Swapped dynamically by JS between Kintsugi Diamond and Butterfly SVG -->
          <svg id="header-svg-icon" class="w-6 h-6 text-amber-300" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2L2 9l10 13 10-13-10-7zm0 3.3L18.4 9 12 17.3 5.6 9 12 5.3z"/>
          </svg>
        </div>
        <div>
          <div class="flex items-center gap-2">
            <span id="brand-title" class="font-display text-xl font-extrabold tracking-tight accent-gradient-text">Carlitos Emporio</span>
            <span class="text-[11px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
              Catálogo en Vivo
            </span>
          </div>
          <p id="brand-subtitle" class="text-xs muted-text m-0">Vitrina Digital Fase 1 · Stock Real, Precio por Menor, Mayorista y Ofertas</p>
        </div>
      </div>

      <!-- Search Input (Instant Filter by Name or SKU) -->
      <div class="relative flex-1 max-w-md min-w-[240px]">
        <input id="search-input" type="text" placeholder="Buscar producto o código SKU..."
               class="w-full rounded-xl pl-4 pr-14 py-2 text-sm bg-black/35 border border-white/20 text-white placeholder:text-white/50 focus:outline-none focus:border-amber-400"/>
        <span class="absolute right-3 top-1/2 -translate-y-1/2 text-[11px] font-bold px-1.5 py-0.5 rounded bg-white/10 text-white/80">CLP</span>
      </div>

      <!-- Brand Edition Switcher (Carlitos Emporio vs Mayte Emporio) -->
      <div class="flex items-center gap-2 bg-black/40 p-1 rounded-xl border border-white/15">
        <button id="btn-brand-carlitos" onclick="setBrand('carlitos')"
                class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5">
          <span>◆</span> Carlitos Emporio (Oro 24K)
        </button>
        <button id="btn-brand-mayte" onclick="setBrand('mayte')"
                class="px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5">
          <span>🦋</span> Mayte Emporio (Morado & Rosado)
        </button>
      </div>
    </div>
  </header>

  <main class="max-w-7xl mx-auto px-4 lg:px-8 py-8 space-y-10">
    <!-- ================= PILLAR 1: FEATURED OFFERS BAND (OFERTAS DESTACADAS) ================= -->
    <section class="offers-banner rounded-2xl p-6 lg:p-8 relative overflow-hidden">
      <div class="flex flex-wrap items-center justify-between gap-4 mb-6">
        <div>
          <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full offer-pill text-xs font-extrabold uppercase tracking-wider mb-2">
            <span>★ OFERTAS ACTIVAS DE LA SEMANA</span>
          </div>
          <h1 id="hero-heading" class="text-2xl lg:text-4xl font-extrabold tracking-tight m-0">
            Ofertas Directas &amp; <span class="accent-gradient-text">Precios por Menor y Mayor</span>
          </h1>
        </div>
        <div class="flex items-center gap-3 text-xs font-semibold muted-text bg-black/35 px-3.5 py-2 rounded-xl border border-white/10">
          <span class="inline-block w-2.5 h-2.5 rounded-full bg-emerald-400"></span>
          <span>Stock actualizado hoy · Valores expresados en Pesos Chilenos (CLP)</span>
        </div>
      </div>

      <!-- 3 Featured Offer Cards -->
      <div id="offers-grid" class="grid grid-cols-1 md:grid-cols-3 gap-5"></div>
    </section>

    <!-- ================= PILLAR 2 & 3: LIVE STOCK & DUAL PRICE CATALOG ================= -->
    <section class="space-y-5">
      <div class="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 class="text-xl lg:text-2xl font-extrabold m-0">Catálogo General: Stock y Precios</h2>
          <p class="text-xs muted-text mt-1 mb-0">Consulta disponibilidad inmediata, precio unitario al detalle y precio mayorista desde 6 unidades.</p>
        </div>

        <!-- Quick Filter Pills -->
        <div id="filter-bar" class="flex flex-wrap items-center gap-2">
          <button onclick="setFilter('ALL')" data-filter="ALL" class="filter-btn filter-btn-active px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all">
            Todos (8)
          </button>
          <button onclick="setFilter('OFFERS')" data-filter="OFFERS" class="filter-btn filter-btn-idle px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all">
            Solo Ofertas (4)
          </button>
          <button onclick="setFilter('IN_STOCK')" data-filter="IN_STOCK" class="filter-btn filter-btn-idle px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all">
            Disponibles en Stock (7)
          </button>
          <button onclick="setFilter('Hogar')" data-filter="Hogar" class="filter-btn filter-btn-idle px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all">
            Hogar
          </button>
          <button onclick="setFilter('Iluminación')" data-filter="Iluminación" class="filter-btn filter-btn-idle px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all">
            Iluminación
          </button>
          <button onclick="setFilter('Organización')" data-filter="Organización" class="filter-btn filter-btn-idle px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all">
            Organización
          </button>
        </div>
      </div>

      <!-- Product Grid -->
      <div id="catalog-grid" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5"></div>
    </section>
  </main>

  <footer class="max-w-7xl mx-auto px-4 lg:px-8 py-8 mt-8 border-t border-white/10 text-center text-xs muted-text">
    <span id="footer-brand-name" class="font-bold">Carlitos Emporio</span> · Vitrina Digital Informativa (Fase 1: Stock, Precios por Menor/Mayor y Ofertas en CLP)
  </footer>

  <script>
    const CATALOG_DATA = {catalog_json_str};
    const PRODUCT_IMAGES = {json.dumps(product_images)};
    let currentFilter = 'ALL';
    let currentSearch = '';

    function formatClp(amount) {{
      return '$ ' + amount.toString().replace(/\\B(?=(\\d{{3}})+(?!\\d))/g, '.');
    }}

    function getStockBadgeHtml(status, label) {{
      if (status === 'IN_STOCK') {{
        return `<div class="w-full py-1.5 px-3 rounded-lg bg-emerald-500/15 border border-emerald-500/40 text-emerald-300 text-xs font-bold flex items-center justify-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-emerald-400"></span> ${{label}}
                </div>`;
      }}
      if (status === 'LOW_STOCK') {{
        return `<div class="w-full py-1.5 px-3 rounded-lg bg-amber-500/20 border border-amber-400/50 text-amber-300 text-xs font-bold flex items-center justify-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-amber-400"></span> ${{label}}
                </div>`;
      }}
      return `<div class="w-full py-1.5 px-3 rounded-lg bg-red-500/15 border border-red-500/40 text-red-300 text-xs font-bold flex items-center justify-center gap-1.5">
                <span class="w-2 h-2 rounded-full bg-red-400"></span> ${{label}}
              </div>`;
    }}

    function renderOffers() {{
      const container = document.getElementById('offers-grid');
      container.innerHTML = CATALOG_DATA.offers.map(item => `
        <div class="product-card rounded-xl p-4 flex flex-col justify-between relative">
          <div>
            <div class="flex items-center justify-between gap-2 mb-2.5">
              <span class="offer-pill text-[11px] font-extrabold px-2.5 py-0.5 rounded-full uppercase tracking-wide">
                ${{item.offerTag}}
              </span>
              <span class="text-[11px] font-mono muted-text">SKU: ${{item.sku}}</span>
            </div>
            <h3 class="text-base font-bold m-0 mb-3">${{item.name}}</h3>
          </div>
          <div class="space-y-2.5">
            <div class="retail-row rounded-lg px-3 py-2 flex items-center justify-between">
              <div>
                <span class="text-xs muted-text block">Precio Oferta Detalle:</span>
                <span class="text-[11px] line-through opacity-60">Antes ${{formatClp(item.previousRetailPriceClp)}}</span>
              </div>
              <span class="text-base font-extrabold">${{formatClp(item.retailPriceClp)}}</span>
            </div>
            <div class="wholesale-box rounded-lg px-3 py-2 flex items-center justify-between">
              <div>
                <span class="text-[11px] font-bold uppercase tracking-wider accent-price block">Precio por Mayor</span>
                <span class="text-[11px] muted-text">${{item.wholesaleRule}}</span>
              </div>
              <div class="text-right">
                <span class="text-xl font-extrabold accent-price">${{formatClp(item.wholesalePriceClp)}}</span>
                <span class="text-[11px] accent-price block">c/u</span>
              </div>
            </div>
            ${{getStockBadgeHtml(item.stockStatus, item.stockLabel)}}
          </div>
        </div>
      `).join('');
    }}

    function renderCatalog() {{
      const container = document.getElementById('catalog-grid');
      const filtered = CATALOG_DATA.catalog.filter(item => {{
        const matchesSearch = !currentSearch ||
          item.name.toLowerCase().includes(currentSearch) ||
          item.sku.toLowerCase().includes(currentSearch);
        if (!matchesSearch) return false;
        if (currentFilter === 'ALL') return true;
        if (currentFilter === 'OFFERS') return item.isOffer;
        if (currentFilter === 'IN_STOCK') return item.stockStatus !== 'OUT_OF_STOCK';
        return item.category === currentFilter;
      }});

      container.innerHTML = filtered.map(item => {{
        const imgUrl = PRODUCT_IMAGES[item.sku] || PRODUCT_IMAGES['MYT-TH500-BK'];
        return `
          <article class="product-card rounded-2xl p-4 flex flex-col justify-between relative">
            <div>
              <!-- Image + Top Badges -->
              <div class="relative h-44 rounded-xl overflow-hidden mb-3 bg-black/40 border border-white/10">
                <img src="${{imgUrl}}" alt="${{item.name}}" class="w-full h-full object-cover"/>
                <div class="absolute top-2.5 left-2.5 px-2 py-0.5 rounded bg-black/75 backdrop-blur-sm text-[10px] font-bold uppercase tracking-wider text-white/90 border border-white/15">
                  ${{item.category}}
                </div>
                ${{item.isOffer ? `
                  <div class="
                    absolute top-2.5 right-2.5 offer-pill text-[11px] font-extrabold px-2.5 py-0.5 rounded-full shadow-lg
                  ">${{item.offerBadge}}</div>
                ` : ''}}
              </div>

              <div class="text-[11px] font-mono muted-text mb-0.5">SKU: ${{item.sku}}</div>
              <h3 class="text-base font-bold m-0 mb-1 leading-snug">${{item.name}}</h3>
              <p class="text-xs muted-text m-0 mb-3 line-clamp-2">${{item.description}}</p>
            </div>

            <div class="space-y-2.5 pt-1">
              <!-- Retail Price Row -->
              <div class="retail-row rounded-lg px-3 py-2 flex items-center justify-between">
                <span class="text-xs muted-text">Precio por Menor (1-5 un.):</span>
                <div class="text-right">
                  ${{item.previousRetailPriceClp ? `<span class="text-[11px] line-through opacity-60 mr-1.5">${{formatClp(item.previousRetailPriceClp)}}</span>` : ''}}
                  <span class="text-sm font-bold">${{formatClp(item.retailPriceClp)}}</span>
                </div>
              </div>

              <!-- Wholesale Price Box -->
              <div class="wholesale-box rounded-xl px-3 py-2.5 flex items-center justify-between">
                <div>
                  <div class="text-[11px] font-extrabold uppercase tracking-wider accent-price">PRECIO POR MAYOR</div>
                  <div class="text-[11px] muted-text">Desde ${{item.wholesaleRule}}</div>
                </div>
                <div class="text-right">
                  <span class="text-xl font-extrabold accent-price leading-none">${{formatClp(item.wholesalePriceClp)}}</span>
                  <span class="text-xs font-bold accent-price block">c/u</span>
                </div>
              </div>

              <!-- Live Stock Semaphore -->
              ${{getStockBadgeHtml(item.stockStatus, item.stockLabel)}}
            </div>
          </article>
        `;
      }}).join('');
    }}

    function setFilter(filterName) {{
      currentFilter = filterName;
      document.querySelectorAll('.filter-btn').forEach(btn => {{
        if (btn.getAttribute('data-filter') === filterName) {{
          btn.className = 'filter-btn filter-btn-active px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all';
        }} else {{
          btn.className = 'filter-btn filter-btn-idle px-3.5 py-1.5 rounded-xl text-xs font-bold transition-all';
        }}
      }});
      renderCatalog();
    }}

    function setBrand(brand) {{
      document.documentElement.setAttribute('data-brand', brand);
      const titleEl = document.getElementById('brand-title');
      const subEl = document.getElementById('brand-subtitle');
      const footerEl = document.getElementById('footer-brand-name');
      const btnCarlitos = document.getElementById('btn-brand-carlitos');
      const btnMayte = document.getElementById('btn-brand-mayte');
      const iconBox = document.getElementById('brand-icon-box');

      if (brand === 'mayte') {{
        titleEl.textContent = 'Mayte Emporio';
        subEl.textContent = 'Vitrina Digital Fase 1 · Edición Morado & Rosado (Mariposas y Corazones SVG)';
        footerEl.textContent = 'Mayte Emporio';
        btnMayte.className = 'px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 bg-pink-500 text-white shadow';
        btnCarlitos.className = 'px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 text-white/70 hover:text-white';
        iconBox.innerHTML = `<svg class="w-6 h-6 text-pink-300" viewBox="0 0 64 64" fill="currentColor">
          <path d="M32 28C22 10 4 6 4 22c0 10 14 14 26 10-12 6-18 18-10 24 6 4 12-6 12-16 0 10 6 20 12 16 8-6 2-18-10-24 12 4 26 0 26-10 0-16-18-12-28 6z"/>
        </svg>`;
      }} else {{
        titleEl.textContent = 'Carlitos Emporio';
        subEl.textContent = 'Vitrina Digital Fase 1 · Edición Mármol Negro Nero Portoro & Oro 24K';
        footerEl.textContent = 'Carlitos Emporio';
        btnCarlitos.className = 'px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 bg-amber-400 text-black shadow';
        btnMayte.className = 'px-3 py-1.5 rounded-lg text-xs font-bold transition-all flex items-center gap-1.5 text-white/70 hover:text-white';
        iconBox.innerHTML = `<svg class="w-6 h-6 text-amber-300" viewBox="0 0 24 24" fill="currentColor">
          <path d="M12 2L2 9l10 13 10-13-10-7zm0 3.3L18.4 9 12 17.3 5.6 9 12 5.3z"/>
        </svg>`;
      }}
    }}

    document.getElementById('search-input').addEventListener('input', (e) => {{
      currentSearch = e.target.value.trim().toLowerCase();
      renderCatalog();
    }});

    renderOffers();
    renderCatalog();
    setBrand('{default_brand}');
  </script>
</body>
</html>
"""
    out_path = os.path.join(LANDING_DIR, filename)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    return out_path


def render_all_previews(svg_path, carlitos_html, mayte_html):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1440, "height": 1020}, device_scale_factor=1.5)

        # 1. Render Mayte SVG background standalone preview
        svg_url = "file:///" + svg_path.replace("\\", "/")
        page.goto(svg_url, wait_until="networkidle")
        page.wait_for_timeout(300)
        svg_png = os.path.join(PREVIEWS_DIR, "bg-mayte-butterflies-hearts.png")
        page.screenshot(path=svg_png, full_page=False)
        shutil.copy2(svg_png, os.path.join(ARTIFACT_DIR, "bg-mayte-butterflies-hearts.png"))

        # 2. Render Carlitos Emporio Showcase (Black Marble & 24K Gold)
        carlitos_url = "file:///" + carlitos_html.replace("\\", "/")
        page.goto(carlitos_url, wait_until="networkidle")
        page.wait_for_timeout(1000)
        carlitos_png = os.path.join(PREVIEWS_DIR, "vitrina-carlitos-emporio.png")
        page.screenshot(path=carlitos_png, full_page=True)
        shutil.copy2(carlitos_png, os.path.join(ARTIFACT_DIR, "vitrina-carlitos-emporio.png"))

        # 3. Render Mayte Emporio Showcase (Purple & Pink + SVG Butterflies & Hearts)
        mayte_url = "file:///" + mayte_html.replace("\\", "/")
        page.goto(mayte_url, wait_until="networkidle")
        page.wait_for_timeout(1000)
        mayte_png = os.path.join(PREVIEWS_DIR, "vitrina-mayte-emporio.png")
        page.screenshot(path=mayte_png, full_page=True)
        shutil.copy2(mayte_png, os.path.join(ARTIFACT_DIR, "vitrina-mayte-emporio.png"))

        browser.close()
    print("All previews rendered successfully!")


if __name__ == "__main__":
    svg_file = generate_mayte_svg()
    build_tokens_css()
    carlitos_file = generate_html_page(default_brand="carlitos", filename="carlitos-emporio.html")
    mayte_file = generate_html_page(default_brand="mayte", filename="mayte-emporio.html")
    generate_html_page(default_brand="carlitos", filename="index.html")
    render_all_previews(svg_file, carlitos_file, mayte_file)
