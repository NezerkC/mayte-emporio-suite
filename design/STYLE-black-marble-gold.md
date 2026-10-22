# Visual Style: Black Marble with Gold Fractures

Approved style for the Mayte Emporio landing page.

## Reference

![Reference](penpot-assets/previews/reference-black-marble-gold.jpg)

Polished black marble repaired with gold (kintsugi look). The gold appears only
where stone fragments meet, never as random decoration.

## Approved result

| Texture (section background) | Product card |
| --- | --- |
| ![Texture](penpot-assets/previews/black-marble-gold-texture.png) | ![Card](penpot-assets/previews/black-marble-gold-card.png) |

## Material rules

1. **Stone:** near-black base (`#040405` to `#16171b`) with soft lighter/darker patches.
2. **Main fracture:** one dominant crack, thick, granular gold with rough edges.
3. **Secondary fractures:** thinner gold cracks that split the stone into fragments.
4. **Craquelure:** many faint grey/olive hairlines across the surface.
5. **Finish:** polished stone with a soft side spotlight from the right and a bottom vignette.

## Gold palette

| Token | Hex |
| --- | --- |
| `gold-deep` | `#7a4d0e` |
| `gold-base` | `#b5801f` |
| `gold-mid` | `#e9bf5c` |
| `gold-highlight` | `#ffe39a` |
| `gold-thin` | `#c9a04a` |

## Source files

- Texture: `penpot-assets/black-marble-gold-texture.svg`
- Card: `penpot-assets/black-marble-gold-card.svg`
- Generator: `tools/generate_marble.py` (fixed seed `20261022`; change the seed to get a new slab with the same look)

## Open decision

Whether product cards use the full fracture texture or a cleaner variant so price
and stock stay readable.
