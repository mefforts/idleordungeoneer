# Embervault, Hollow Crypt and Astral Rift

These plates belong to the 3D combat floor. They use the existing material and normal slots. A single world-space layout supplies both color and relief. All four cardinal approaches remain open on the 50 authored floors in these three zones. The large landmarks still use the existing collision shapes at their new positions.

| Plate | Upper left | Upper right | Lower left | Lower right |
| --- | --- | --- | --- | --- |
| Kiln | Burnished blue basalt | Kiln firebrick | Hot glass beneath the grille | Riveted gunmetal |
| Nave | Mossy yard | Chevron marble | Burial shale | Feather and acanthus border |
| Astrolabe | Indigo slate | Opal glass | Exposed crystals | Engraved measuring scale |

The material painter in `src/combat-environment-3d.js` works in rotated district coordinates. The outer workshop starts with cool stone and wheel tracks. The last forge uses broad staggered steel decks and a continuous grate above orange glass. The glow is stationary and decorative. The Crypt alternates a broken garden path, a pale nave and a dark funerary aisle. The Rift follows tilted and fractured brass surveying lines. No floor decoration causes damage or changes movement.

## Rebuild

The three untouched AI-generated source plates in `reference/` are 1254-pixel squares. They remain outside the runtime. The packer verifies each source digest, chooses two low-error wrapping seams per texture, then calculates matched relief before JPEG compression. The Crypt frieze wraps along its length only and retains the outer metal borders.

Use Node 22 and ImageMagick 6 from the repository root. The first command writes the 24 production JPEGs. An optional destination argument writes to a scratch directory instead.

```sh
node art/terrain/pack-depths.cjs
npm run build
node tests/depth-routes.cjs
node tests/environment-composition.cjs
node tests/ground-site-frames.cjs
node tests/3d-terrain.cjs
node tests/coherent-lighting.cjs
node tests/depth-materials.cjs
```

The browser review uses the real combat renderer with a controlled unarmored hero, six staged enemies and a fixed mobile quality tier. It records arrival and crowd views for the three depth bands of each biome. Set `DEPTH_WIDTH` to 320, 390 or 430, or `DEPTH_ZONE` to 1, 2 or 3 for a single biome. `DEPTH_FILM=1` advances the game using automatic combat for 30 frames. `DEPTH_BASE` can point to an earlier standalone HTML file to capture its views. Reports and images are written under `test-results/depth-art/`.
