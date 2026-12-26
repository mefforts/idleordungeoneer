# Blackglass Sculpture — integration notes (12.9.0)

The detailed renderer uses the same game state as the classic renderer. Its asset set is self-contained, originally authored for Idle or Dungeoneer, and sourced from the separate editable Blender art masters. There are no runtime asset servers or external scripts; the pinned Three.js loader and skeleton utilities retain their MIT license.

## Asset catalog

| Asset | In-game use | Geometry |
|---|---|---:|
| Oathbound | Adventurer, 3 modular wardrobes, 39 outfit slots, six authored weapons, including a deforming bow and nocked arrow | Mobile-batched slot meshes; inspectable high-density authoring master |
| Mourning Regent | Crypt, Pale Sovereign | 74k triangles |
| Cathedral | Six reusable modules: arch, column, ruin, tomb, brazier, rime | 27k triangles across the catalog |
| Cathedral floor | Two textured surface bakes plus corresponding physical normal maps for Crypt depths | Single floor plane |
| Overgrowth creatures | Six existing woodland species, eighteen skeletal clips, adaptive near/far meshes | 11–16k near; 6–10k far per creature |
| Overgrowth guardians | Root Sentinel, Bramble Warden and Elder Grove: fifteen skeletal clips, independent finger, jaw, root and canopy articulation, elite echo LOD | 28–55k near; 15–31k echo |
| Overgrowth landmarks | Twelve authored modules, oak canopies, weathered shrines, rock, roots, deadwood, ferns and fungi | 7–32k near; 3–14k distance per module |
| Overgrowth floor | Four new painted surface maps plus relief; world-locked trails, clearings, slate and leaf banks | Single floor plane |
| Overgrowth understory | Six compact meshes derived from the landmark master; instanced according to terrain regions | 352–1070 triangles per patch |

The original rig, skin weights, UVs, painted/sculpted surface detail and animation keyframes are retained. The game uses 512px color maps and 256px surface maps, gzip-compressed binary glTF. The Overgrowth regular creatures and all twelve of its main landmarks are also upgraded. The forest floor uses a continuous visual trail/clearing field in world coordinates, matching color and normal blending, distinct depth-band paving, and a 512–1024-pixel adaptive directional shadow map with a bounded number of nearby casters. Distant scenery and distant or crowded enemies reuse reduced geometry on the same skeleton; facial geometry is preserved. The three Overgrowth bosses now use original sculpted rigs and authored idle/travel/contact/invocation/stagger clips. Elite echoes use the same rigs with lower detail. Other biome enemies and landscapes remain on their prior models apart from the Cathedral upgrades. Woodland understory now uses six mesh derivatives of the native landmark master, with smaller textures and deterministic placement against the painted path field. Lower-quality rendering thins only distant cover. Other biome dressing and decals retain the prior instanced geometry. The render layer deliberately does not change collision footprints, attack ranges, wave or loot rules, or save progression. The cathedral exhibition scene is not copied into the infinite arena: its landmark modules take the dimensions of the existing obstacles. The Crypt floor now receives true normal-map relief and bounded character/landmark shadows. The decorative court's brass colors are muted to avoid confusion with active telegraphs.

Distinct armor disciplines use selected combinations of the original modular slots and kit palettes; exact alternate hairstyle, eye and travel garment geometry remains available in Lite 3D. HD uses the sculpted face with saved color adjustments. Eight weighted facial joints provide a fitted blink and combat expression on the existing skin; reduced-motion mode keeps them neutral. A visually restrained contour highlights dark actor silhouettes while preserving PBR material and shadows, and canopy lighting adds broad world-locked light variation to the forest floor. Inventory previews use the actual equipped hero model and existing WebGL context; the rotatable inspection view renders only when input, dimensions or gear change, and includes a closer detail view. The updated headwear and footwear retain the same slot and skin hierarchy, with tailored cloth, shaped plates, actual seam/edge geometry, fitted hair and flexed leather. The updated adventurer has six existing clips plus fifteen new weapon-style stance, advance and attack clips. All new clips have collision-constrained baked cloth controls, and the visible bow has independently animated limbs, string and nocked arrow. Rendering adapts to sustained frame intervals: 320k/530k/850k pixel budgets, fewer shadow casters and less frequent shadow passes at lower budgets, geometry distance selection, shared skeleton palettes within actors and cached paused backdrops. This is an adaptive policy, not a measured phone frame-rate promise. Additional creature sculpting outside Overgrowth remains future work.

## Rebuild

- `npm ci` and `npm run build` rebuild the standalone page with all assets embedded.
- `python scripts/pack-sculpture.py HERO.glb REGENT.glb LANDMARKS.glb` prepares the three authoring exports. The source and resulting package hashes are in `assets/sculpture/manifest.json`.
- `blender -b Cathedral.blend -P scripts/export-sculpture-landmarks.py -- landmarks.glb` exports the reusable landmark modules.
- `blender -b Cathedral.blend -P scripts/bake-sculpture-floor.py -- floor.png` bakes the overhead floor; `python scripts/pack-sculpture-floor.py floor.png` prepares the baked tiles.
- `blender -b Cathedral.blend -P scripts/bake-sculpture-floor-normal.py -- floor-normal.png` and `python scripts/pack-sculpture-floor-normal.py floor-normal.png` reproduce the matching geometric normal maps. Mirrored paver crops account for normal direction.
- The weapon refinement sources and editable native Blender master are documented in [art/armory](art/armory/README.md).
- The forest art sources and editable native Blender masters are documented in [art/overgrowth](art/overgrowth/README.md).
- `npm run package` writes and verifies the ZIP, containing only the standalone HTML and launch instructions.

## Validation

The new terrain check (tests/3d-terrain.cjs) verifies material partitions, progression through the three woodland depths, bank placement, the open spawn clearing and projection compensation.

`node tests/3d-sculpture.cjs` parses the actual embedded GLBs with the embedded glTF loader, verifies the package hashes and lack of external references, and tests all ten outfits, eighteen weapon/tier states per outfit, twenty-four hero/regent animations plus eighteen forest animations and fifteen guardian animations, sampled skinning, independent rig instances, matching landmark dimensions, two levels of forest, guardian and landmark geometry, and correct boss selection. It does not measure GPU rendering speed. `node tests/3d-render-budget.cjs` checks pixel/size caps, hysteresis, pause behavior, and recovery; the browser test checks actual render caching and selected weapon clips. `node tests/3d-models.cjs` verifies the existing 36 models, 48 scenery variants, ten classic outfits and eighteen weapon states. `npm run check:balance` checks the unchanged balance catalog. The browser suite and physical phone performance require a working browser/GPU; Lite and 2D remain supported.
