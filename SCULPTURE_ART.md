# Blackglass Sculpture — integration notes (12.4.0)

The detailed renderer uses the same game state as the classic renderer. Its asset set is self-contained, originally authored for Idle or Dungeoneer, and sourced from the separate editable Blender art masters. There are no runtime asset servers or external scripts; the pinned Three.js loader and skeleton utilities retain their MIT license.

## Asset catalog

| Asset | In-game use | Geometry |
|---|---|---:|
| Oathbound | Adventurer, 3 modular wardrobes, 39 outfit slots, five authored weapons plus the classic bow | Approximately 83–112k visible triangles per outfit with sword |
| Mourning Regent | Crypt, Pale Sovereign | 74k triangles |
| Cathedral | Six reusable modules: arch, column, ruin, tomb, brazier, rime | 27k triangles across the catalog |
| Cathedral floor | Two textured surface bakes for Crypt depths | Single floor plane |

The original rig, skin weights, UVs, painted/sculpted surface detail and animation keyframes are retained. The game uses 512px color maps and 256px surface maps, gzip-compressed binary glTF. Other enemies and other biome landscapes retain their prior models. The render layer deliberately does not change collision footprints, attack ranges, wave or loot rules, or save progression. The cathedral exhibition scene is not copied into the infinite arena: its landmark modules take the dimensions of the existing obstacles. The decorative court's brass colors are muted to avoid confusion with active telegraphs.

Distinct armor disciplines use selected combinations of the original modular slots and kit palettes; exact alternate hairstyle, eye and travel garment geometry remains available in Lite 3D. HD uses the sculpted face with saved color adjustments. The current sword-based attack animation is reused across weapon styles; a dedicated bow rig, stance-specific casts and broader creature sculpting are future art work, not prerequisites for the classic combat loop.

## Rebuild

- `npm ci` and `npm run build` rebuild the standalone page with all assets embedded.
- `python scripts/pack-sculpture.py HERO.glb REGENT.glb LANDMARKS.glb` prepares the three authoring exports. The source and resulting package hashes are in `assets/sculpture/manifest.json`.
- `blender -b Cathedral.blend -P scripts/export-sculpture-landmarks.py -- landmarks.glb` exports the reusable landmark modules.
- `blender -b Cathedral.blend -P scripts/bake-sculpture-floor.py -- floor.png` bakes the overhead floor; `python scripts/pack-sculpture-floor.py floor.png` prepares the baked tiles.
- `npm run package` writes and verifies the ZIP, containing only the standalone HTML and launch instructions.

## Validation

`node tests/3d-sculpture.cjs` parses the actual embedded GLBs with the embedded glTF loader, verifies the package hashes and lack of external references, and tests all ten outfits, eighteen weapon/tier states per outfit, nine animations, sampled skinning, independent rig instances, landmark dimensions and correct boss selection. It does not measure GPU rendering speed. `node tests/3d-models.cjs` verifies the existing 36 models, 48 scenery variants, ten classic outfits and eighteen weapon states. `npm run check:balance` checks the unchanged balance catalog. The browser suite and physical phone performance require a working browser/GPU; Lite and 2D remain supported.
