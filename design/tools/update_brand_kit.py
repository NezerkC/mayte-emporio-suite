import re
from pathlib import Path

path = Path(r"c:\Users\lolpl\OneDrive\Escritorio\emporio project\design\brand-kit\index.html")
text = path.read_text(encoding="utf-8")

new_palette = """    const palette = [
      { group: "Obsidian Black (Minorista / Retail)", items: [
        ["marble-dark-950", "#0d0f12", "Retail deepest canvas"],
        ["marble-dark-900", "#16191f", "Retail section background"],
        ["marble-dark-800", "#212428", "Retail card surface"],
        ["marble-dark-700", "#333740", "Retail borders"] ] },
      { group: "Carrara White (Mayorista / Wholesale)", items: [
        ["marble-light-50", "#ffffff", "Wholesale pure canvas"],
        ["marble-light-100", "#f8f9fa", "Wholesale section background"],
        ["marble-light-200", "#e5e7ea", "Wholesale stone surface"],
        ["marble-light-300", "#cfcfcf", "Wholesale borders"],
        ["marble-light-900", "#0f172a", "Wholesale high-contrast text"] ] },
      { group: "Molten Gold (Kintsugi Connective Core)", items: [
        ["gold-deep", "#7a4d0e", "Shadow edge"],
        ["gold-base", "#a48b57", "Antique gold fissure"],
        ["gold-mid", "#bba26a", "Molten seam and badges"],
        ["gold-highlight", "#dcc485", "Luminous gold CTAs"],
        ["gold-specular", "#ffe39a", "Specular white-gold sparkle"] ] },
      { group: "Direct Action and Stock", items: [
        ["status-whatsapp", "#25d366", "WhatsApp Instant Quote"],
        ["status-in-stock", "#10b981", "In stock indicator"],
        ["status-low-stock", "#f59e0b", "Last units available"] ] }
    ];"""

pattern = r"const palette = \[.*?\];"
updated = re.sub(pattern, new_palette.strip(), text, flags=re.S)

# Update hero background to split marble
updated = updated.replace("../penpot-assets/black-marble-gold-texture.svg", "../assets/kintsugi-split-marble-texture.svg")

path.write_text(updated, encoding="utf-8")
print("Updated successfully")
