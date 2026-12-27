# Blackglass Sculpture — integration notes (12.33.0)

The detailed renderer uses the same game state as the classic renderer. Its asset set is self-contained, originally authored for Idle or Dungeoneer, and sourced from the separate editable Blender art masters. There are no runtime asset servers or external scripts; the pinned Three.js loader and skeleton utilities retain their MIT license.

## The Living Bestiary

[Four mobile captures](art/review-mobile/living-bestiary/chambers.webp) show the live near-detail rigs against the courts in `assets/ui/bestiary-chambers.webp`. Each court occupies a quarter of the image. Keep the dais under the same ground line when replacing one. The gallery positions the soft contact shadow separately from the battlefield floor.

The camera fits eight samples of each skinned action and caches their combined bounds, including a second projection at 45 degrees. It looks down on low crawlers and centers winged forms in the opening. Playing a clip reuses a single render target and pixel buffer. Entry is still, scrubbing or hiding the tab pauses playback, and closing the viewer releases the clone.

Run `npm run test:living-bestiary` after rebuilding. It checks entry discovery, clip playback, step controls, rotation, layout, return focus and the tracked Iron job flow.

## Moon Moth

The [Warding library](art/armory/warding/README.md) contains the swallow shuttle, star graver and two gestures on the Iron Vigil rig. The new workpieces use the positions, local axes and phase intervals in the catalog. The weaver passes a shuttle through 28 threads, beats the cloth with the left hand and sends a short ripple down the panel. In the sanctuary the graver traces four edges on a tilted stone. Each segment appears beneath the tip. Both scenes reuse the skinned hero, worn kit, camera and transparent shadow receiver.

The Rift's inlaid glass and gilt ribs use the existing painted shard material. One instanced submission draws the visible instruments at the corresponding site transforms. Their open center preserves the path through the courtyard. They have no collision or hazard logic.

After building, run `npm run test:moon-moth` for contact checks on both skeletons, the loom and altar, the Rift floor, Auto transitions, supplies and the first point prompt.

## Windfall

Open the [Timber Stations](art/armory/timber/README.md) library to edit the bearded axe, drawknife and paired grips. The 129 samples in each clip drive the original Iron Vigil skeleton. The axe contacts the wood at 62.5% of the cycle. At the fletcher’s bench the cradle holds the shaft stationary while the edge follows a 285 mm pass. The contact audit decodes the shipping catalog against both hero rigs.

The model and workpiece share a transparent stage. The camera measures persistent job notices when the interface refreshes, then fits the action beneath them or beside them. A shadow receiver grounds the models in four painted settings. The lowest graphics setting retains contact shading and skips the moving shadow map. The [workshop sheets](assets/skilling/README.md) are independent of the player's equipment.

In combat the starter outfit uses a raised gaze, a wider shoulder line and a deeper crimson scarf. The adjustment is confined to the field actor. Terrain and the causeway now use the same directional shadow sample for their cool shaded color. Slower graphics tiers attenuate this tint while they reuse a previous frame’s shadow.

Run `npm run build` followed by `npm run test:windfall` to check tool registration, animated stages, shared lighting and apprentice progression.

## The Twelve Guardians

The [Embervault](art/ember-guardians/README.md), [Hollow Crypt](art/guardians/BLACKGLASS.md) and [Astral Rift](art/rift-bestiary/code/constellation.py) bring eight more guardians into the detailed renderer. All eight have a shared face layer, a near and far body on the same rig, and five skeletal actions each. The Pale Sovereign retains its own skeleton and action set. These actors also appear in the discovered Bestiary.

| Gallery | Editable pieces | Joints | New actions | Packed images |
| --- | ---: | ---: | ---: | ---: |
| [Embervault Guardians](art/ember-guardians/native/Embervault-Guardians.blend) | 577 | 78 | 15 | 6 |
| [Blackglass Sentries](art/guardians/native/Blackglass-Sentries.blend) | 398 | 47 | 10 | 0 |
| [Broken Hours](art/rift-bestiary/native/Broken-Hours.blend) | 459 | 46 | 15 | 10 |

The [regional exporter](art/guardians/guardian_export.py) keeps the editable master separate from its joined game geometry. [The packer](art/guardians/pack_guardians.py) takes a GLB and emits one compact BGL2 stream with its manifest entry. For example, run the following from the project root with Blender 5.1.2 and the Python build dependencies.

```sh
blender -b art/rift-bestiary/native/Broken-Hours.blend --python-exit-code 1 -P art/rift-bestiary/code/review_hours.py -- build/hours/riftGuardians.glb
python art/guardians/pack_guardians.py build/hours/riftGuardians.glb build/hours/packed
```

The online game requests the regional guardian catalog on a pack kill or when an eligible boss enters play. Opening an unlocked Bestiary entry can also request that catalog. The ZIP embeds the same data. The camera reserves crown height, including the celestial rigs' elevation. A sweep uses the bearing of the committed fan in projected ground space. The attack clip reaches its authored strike pose at the end of the warning. The follow-through stays on the actor and never adds a hit to game state.

Run `npm run test:guardians` to check decoded geometry, both detail levels, pose selection, screen coverage and the Bestiary controls. The portrait tests are synthetic encounters in a browser. Device performance still needs testing on physical phones.

## The First Lesson

- The travel hair is built from 48 painted locks. The crest and pale forelock keep the iris sight lines open. Both hero exports share the haircut, helmet and earring slots.
- The fitted leg plates move with the gait. Their hip-mounted leather faces take the leg dye, while dark leather on the belt and pouches retains its original pigment. Select the chest, leg or boot tab from a face close-up to frame the whole outfit.
- One instanced draw carries the visible segments of the Walking Hedge. Projection accounts for the height and angle of every leaf tip. The original rails and collision test determine where to cross.
- Combat paint softens the narrowest shade transitions on hair and armor with screen derivatives. The label pass reserves the hero, hostile faces, health bars and the selected control side before placing new numbers. A fresh save now uses the same damage markers, blade contact sparks and guardian framing as a player who has explicitly enabled 3D.
- Run `npm run test:first-lesson` after building. The layout checks cover both HUD hands and reduced motion. Browser coverage includes interrupted trials, direct purchases, all three styles, tilted hedges and the travel wardrobe.

## The Heartwood Watch

The three [Overgrowth guardians](art/overgrowth/guardians/) share their original skeletons and attack clips. The gallery includes both the full boss and smaller Echo meshes. The Cinematic camera accounts for projected height and temporarily raises the view during combat rendering. It restores the simulation camera before the next tick. The name and windup of the primary boss appear beside its health bar.

The [travel kit](art/armory/lantern_vow.py) keeps the sword arm free beneath a diagonal scarf. A [motion layer](src/travel-wind.js) applies offsets to the free ends of the scarf after the mixer. It clears its previous contribution before the next sample and disengages for attack and work poses. The measured offsets are checked against the editable Blender master.

The [blade trail](src/combat-blade-trail.js) uses available vertices between measured contact poses. It follows the moving grip and preserves blade length within the existing three mesh budgets. The hit test reads the original samples.

Run `npm run test:heartwood` after building. The rig and camera tests need WebGL. After the motion test writes its samples, replay them with the command below.

```sh
blender -b art/armory/native/Oathbound-Armory.blend --python-exit-code 1 -P art/armory/lantern_wind_fit.py -- test-results/travel-wind
```

## The Lantern Crossing

The [gate](art/overgrowth/lantern_gate.py) and pennants share the acorn silhouette of the loading illustration. The winding floor mesh is cached per scene and leaves obstacle anchors, the player and hazard shapes unchanged. The Crypt galleries now share the fitted slate of the mausoleum.

The [portrait finish](art/armory/vigil_finish.py) exposes the ear folds and adjusts cheek and lip normals. [Expression controls](src/vigil-expression.js) layer focus, victory and defeat over the existing animation. The combat model uses the same controls.

Initial loading draws the gate before the 3D library. The title screen skips the hidden arena. Region geometry loads first, followed by the guardian catalog on the first kill. The phone renderer can spend more of the existing pixel budget on high-density screens and reduce it after sustained slow frames.

Run `npm run test:lantern-crossing` after building. The path and expression checks need WebGL.

## The Ember Atlas

The [portrait work](art/armory/vigil_planes.py) shapes the cheeks, nose and lips on the existing rig, with small light catches in the eyes and joint-driven expressions. The game uses the full model for inspection and a separate lighter version for combat.

The [Crypt gallery](art/crypt/) includes a bronze gate and a votive brazier. Each distance tier carries a flame and a pair of moth wings. The local motion follows the simulation clock. Pause and reduced motion leave the flame still.

The [travel screen and workshop](src/chapters.css) share two illustrated strips. The Overgrowth route is a single painting behind five keyboard-accessible buttons. The nine armor icons are renders of the wearable sets. All six weapon illustrations share their silhouettes across crafting, inventory and the Codex.

Run `npm run test:ember-atlas` after building. Set `REVIEW_HD=1` to verify the native inventory portrait with a WebGL browser.

## The Iron Commission

The [Kestrel ranger](art/armory/ranger.py) and [Citadel knight](art/armory/knight.py) use the shared regalia loader with separate combat and inspection meshes. Each has three equipment ranks. The headpiece can be hidden independently. The mantle and split tabard use floor contact after skinning so the falling hero can drag the cloth outward at the shoulders as well as the hem.

The [fitting room lighting](src/fitting-room.js) also lights the field portrait. On an appearance change, the renderer draws the new combat rig once at 122 × 122 before placing it in the arena. The portrait keeps a copy of those pixels through subsequent movement, attacks and weapon changes. The existing 3D canvas, skeleton and wardrobe supply the image.

The [fitted locks](art/armory/regalia_fringe.py) follow the original head joint and hair dye under the cap, hood and helm. Removing headgear restores the selected full hairstyle.

The [Embervault foundry](art/embervault/) has separate models for the open hearth and the pouring vessel. Their fired iron feeds the existing lighting. The geometry and material checks cover both distances.

The [Last Astronomer](art/firmament/) reworks the existing Rift armillary at both viewing distances. Its stone hand and crystal instrument use the original site and collision footprint. The tests inspect the sight lines through the rings and compare the resulting draw budget.

## The Lantern Guard

The [Lantern Parry](art/armory/parry/) uses the adventurer’s native shoulder, wrist, glove, foot and cloth controls. A separate lighting response and two open leaves signal the block without covering the hero’s face.

[Meridian](art/armory/astronomer.py) adds three grades of tailored robes, an optical hood and an astrolabe on the back. The [garment loader](src/regalia-fit.js) reuses the existing skeleton and corrects the hem against the ground during collapse. [The equipment test](tests/hero-regalia.cjs) checks both rig densities, helmet visibility, blade and staff poses, and workshop tools.

The [terrain sources](art/terrain/) supply three new sets of painted stone, metal and crystal. The material tests check transitions and the route test checks straight approaches on each of the 55 later floors. [The control atlas](assets/ui/lantern-icons.webp) shares the acorn lantern, saddle leather and brass inlays.

## The Lantern Mirror

[Vigil Gaze](art/armory/vigil_gaze.py) refines the eyes, gaze and lid margins on the existing adventurer. The [hair study](art/armory/crest_cuts.py) contributes five interchangeable cuts at both densities. The starter uses its original hair geometry. Each replacement keeps the head joint, material, earring and helmet behavior. Colored hair retains the light and dark bands along the locks. Leather panels read dye from their own slot.

The wardrobe borrows the active renderer, poses its own actor, and restores the main viewport on close. Its work poses use real tool sockets. Portrait previews and the full actor share the same camera and light rig. [Wardrobe tests](tests/wardrobe-room.cjs) operate the title UI, check rendered changes, and revisit saved choices after a reload.

## Ash Fall

The [source action and contact study](art/armory/cut/) drive the native one-handed sword. The combat timer remains authoritative. The presentation uses the same target ranking during approach and samples the contact pose at frame 28 of 64 when damage lands. Position and height are recorded even for a lethal hit. A close-range surface query uses the animated blade segment and the target’s current skinned triangles. If that query is unavailable or misses, sparks use a body estimate. The ordinary impact budget still caps contact queries at two per simulation frame.

The six Overgrowth forms share the original [native masters](art/overgrowth/) and the same two-level combat renderer. Ash Fall revises the hound, capling and crawler. Each remains bound to its original gameplay identity, so a saved wave keeps its encounters.

## Iron Vigil

The adventurer uses the Hedgeward doublet, Lantern Crest and Ash Branch sword stance. The armory sources are in [art/armory](art/armory/). The separate [Iron Vigil rig](art/armory/labor/README.md) adds the two work clips, pick and hammer. The mine and smithy share a WebGL context with the dungeon. A dedicated copy of the equipped character keeps the work poses and tools separate from the combat mixer. The stage in `src/labor-stage.js` places the rock or anvil against the lowest point of the tool swing. Crafting and ingredient use follow the game clock.

The original Overgrowth masters now include the maple sapling and velvet stag beetle, swept crowns and moon bracken. See [art/overgrowth](art/overgrowth/) for native scenes and export scripts. The close and distant representations, phone captures and workbench contact checks are covered in `npm run test:iron-vigil`. Use a WebGL-capable Chromium for the assembled game.

## Baseline asset catalog

| Asset | In-game use | Geometry |
|---|---|---:|
| Oathbound | Adventurer, 3 modular wardrobes, 39 outfit slots, six authored weapons, including a deforming bow and nocked arrow | 29k active combat / 124–147k active inspection triangles with sword; unchanged 21-clip rig and modular wardrobe |
| Mourning Regent | Crypt, Pale Sovereign | 74k triangles |
| Firmament landmarks | Twelve original Rift landmark modules; near/far geometry, open geode shell, actual silverwork and cratered crescents | 1.6–19k near; reduced distant meshes |
| Firmament floor | Four painted, world-locked slate/observatory/shard/inlay surfaces and matched relief across three depths | Single floor plane |
| Firmament detail | Six compact instanced broken slate, quartz and silverwork variants | 200–320 triangles per patch |
| Embervault landmarks | Twelve existing Foundry categories with separately modeled near/far geometry, hollow masonry, forged hardware and volcanic surfaces | 2–19k near; 0.8–6.4k far per module |
| Embervault floor | Four painted material fields and matching normal maps, three depths | Single floor plane |
| Embervault detail | Six compact instanced cinder, brick, hardware and grate variants | 220–352 triangles per patch |
| Crypt landmarks | All twelve existing landmarks plus original rime cluster, each with edited native geometry and near/far meshes | See actual catalog totals in manifest |
| Crypt floor | Four painted surface bakes (slate, marble, rubble, brass edging) and physical normal maps across all three depths | Single floor plane |
| Crypt ground relics | Six low geometry mesh variants in deterministic side aisles | Compact instanced meshes |
| Overgrowth creatures | Six existing woodland species, eighteen skeletal clips, adaptive near/far meshes | 11–16k near; 6–10k far per creature |
| Overgrowth guardians | Root Sentinel, Bramble Warden and Elder Grove: fifteen skeletal clips, independent finger, jaw, root and canopy articulation, elite echo LOD | 28–55k near; 15–31k echo |
| Overgrowth landmarks | Twelve authored modules, oak canopies, weathered shrines, rock, roots, deadwood, ferns and fungi | 7–32k near; 3–14k distance per module |
| Overgrowth floor | Four new painted surface maps plus relief; world-locked trails, clearings, slate and leaf banks | Single floor plane |
| Overgrowth understory | Six compact meshes derived from the landmark master; instanced according to terrain regions | 352–1070 triangles per patch |

The original rig, skin weights, UVs, painted/sculpted surface detail and animation keyframes are retained. Inspection uses 512px color and 256px surface maps; the combat actor uses 256/128px textures and specifically reduced constituent surface meshes. Both are embedded as separate inert gzip-compressed binary glTF payloads. The high-density version is decoded only for a visible portrait or inspection (or as fallback). Decoded asset nodes are released; inactive-biome payloads are not base64-decoded or JSON-parsed on startup. Geometry streams use subpixel fixed-grid precision (positions within 0.000031 authored units, normals within 0.000245 per component, UVs within 0.000062) before gzip compression, without changing topology, skin weights, animation, materials or textures. Native Blender sources retain full precision. The Overgrowth regular creatures and all twelve of its main landmarks are also upgraded. The forest floor uses a continuous visual trail/clearing field in world coordinates, matching color and normal blending, distinct depth-band paving, and a 512–1024-pixel adaptive directional shadow map with a bounded number of nearby casters. Distant scenery and distant or crowded enemies reuse reduced geometry on the same skeleton; facial geometry is preserved. The three Overgrowth bosses now use original sculpted rigs and authored idle/travel/contact/invocation/stagger clips. Elite echoes use the same rigs with lower detail. Other biome enemies and landscapes remain on their prior models apart from the Cathedral upgrades. Woodland understory now uses six mesh derivatives of the native landmark master, with smaller textures and deterministic placement against the painted path field. Lower-quality rendering thins only distant cover. Crypt dressing now uses six small derived relics, with the nave kept open. Foundry dressing now uses six compact instanced fragments composed according to the side-bay terrain field. Rift dressing now uses six seated ground fragments and a world-locked gallery field. All four biomes use separate native landmark catalogs, true distance meshes and floor normals; legacy decals remain on their prior instanced geometry. Rift fixtures use at most three bounded cold lights on existing celestial landmarks. The Foundry uses a bounded number of nearby lamps on its existing luminous fixtures. The combat-view elevation is 35.64 degrees, with ground projection compensated through the same shared Z transform; actor and tall-landmark height is visual only. The render layer deliberately does not change collision footprints, attack ranges, wave or loot rules, or save progression. The cathedral exhibition scene is not copied into the infinite arena: its landmark modules take the dimensions of the existing obstacles. The Crypt floor now receives true normal-map relief and bounded character/landmark shadows. The decorative court's brass colors are muted to avoid confusion with active telegraphs. The Crypt uses twelve remodeled landmarks, stage-specific nave bands and a maximum of three nearby real point lights assigned to existing luminous fixtures. A separate static inspection shadow map uses the same WebGL renderer and restores combat shadow settings.

Distinct armor disciplines use selected combinations of the original modular slots and kit palettes; exact alternate hairstyle, eye and travel garment geometry remains available in Lite 3D. HD uses the sculpted face with saved color adjustments. Eight weighted facial joints provide a fitted blink and combat expression on the existing skin; reduced-motion mode keeps them neutral. A visually restrained contour highlights dark actor silhouettes while preserving PBR material and shadows, and canopy lighting adds broad world-locked light variation to the forest floor. Inventory previews use the actual equipped hero model and existing WebGL context; the rotatable inspection view renders only when input, dimensions or gear change, and includes a closer detail view. The updated headwear and footwear retain the same slot and skin hierarchy, with tailored cloth, shaped plates, actual seam/edge geometry, fitted hair and flexed leather. The updated adventurer has six existing clips plus fifteen new weapon-style stance, advance and attack clips. All new clips have collision-constrained baked cloth controls, and the visible bow has independently animated limbs, string and nocked arrow. Rendering adapts to sustained frame intervals: 320k/530k/850k pixel budgets, fewer shadow casters and less frequent shadow passes at lower budgets, geometry distance selection, shared skeleton palettes within actors and cached paused backdrops. This is an adaptive policy, not a measured phone frame-rate promise. Additional creature sculpting outside Overgrowth remains future work.

## Rebuild

- `npm ci` and `npm run build` rebuild the standalone page with all assets embedded.
- `python scripts/pack-sculpture.py HERO.glb REGENT.glb LANDMARKS.glb` prepares the three authoring exports. The source and resulting package hashes are in `assets/sculpture/manifest.json`.
- `blender -b Cathedral.blend -P scripts/export-sculpture-landmarks.py -- landmarks.glb` exports the reusable landmark modules.
- `blender -b Cathedral.blend -P scripts/bake-sculpture-floor.py -- floor.png` bakes the overhead floor; `python scripts/pack-sculpture-floor.py floor.png` prepares the baked tiles.
- `blender -b Cathedral.blend -P scripts/bake-sculpture-floor-normal.py -- floor-normal.png` and `python scripts/pack-sculpture-floor-normal.py floor-normal.png` reproduce the matching geometric normal maps. Mirrored paver crops account for normal direction.
- The weapon refinement sources and editable native Blender master are documented in [art/armory](art/armory/README.md).
- `python3 scripts/compact-sculpture.py [catalog ...]` applies the documented bounded precision pass to packed geometry streams.
- The Rift source and native observatory sculpture gallery are documented in [art/firmament](art/firmament/README.md).
- The forged Foundry source and editable art master are documented in [art/embervault](art/embervault/README.md).
- The restored crypt source and native gallery are documented in [art/crypt](art/crypt/README.md).
- The forest art sources and editable native Blender masters are documented in [art/overgrowth](art/overgrowth/README.md).
- `npm run package` writes and verifies the ZIP, containing only the standalone HTML and launch instructions.

## Validation

The mesh checks include exact modular parity, independently animated skin in all combat outfit and weapon states, real crossfade weights including interrupted transitions, and portrait mesh selection. The new terrain check (tests/3d-terrain.cjs) verifies material partitions, progression through the three woodland depths, bank placement, the open spawn clearing, Crypt, Foundry and Rift material partitions, deterministic side-aisle relief and projection compensation.

`node tests/3d-sculpture.cjs` parses the actual embedded GLBs with the embedded glTF loader, verifies the package hashes and lack of external references, and tests all ten outfits, eighteen weapon/tier states per outfit, twenty-four hero/regent animations plus eighteen forest animations and fifteen guardian animations, sampled skinning, independent rig instances, matching landmark dimensions, two levels of forest, guardian and landmark geometry, and correct boss selection. It does not measure GPU rendering speed. `node tests/3d-render-budget.cjs` checks pixel/size caps, hysteresis, pause behavior, and recovery; the browser test checks actual render caching and selected weapon clips. `node tests/3d-models.cjs` verifies the existing 36 models, 48 scenery variants, ten classic outfits and eighteen weapon states. `npm run check:balance` checks the unchanged balance catalog. The browser suite and physical phone performance require a working browser/GPU; Lite and 2D remain supported.


## Sepulchral Bestiary and lossless stream packing (12.14)

The six regular Crypt creatures now have independently authored native
sculpts and distinct skeletal/cloth animation. Their existing visual-type
mapping, enemy anchors, effective contact radii and game simulation remain
unchanged. Hovering species have visual offsets only. The editable Blender
source, original surface paintings, native textures and production instructions
are in `art/crypt-bestiary/`.

The standalone asset loader also supports the BGL2 stream envelope: gzip
around a bounded, reversible accessor preconditioner. Dense exclusive
attribute streams are byte-transposed and optionally delta-coded; exact
binary-grid positions/UVs can be converted reversibly to integer predictions.
The decoder restores the exact existing GLB before GLTFLoader sees it,
including every image, joint, weight, index, animation, material and float
bit. Native data and the 12.12 fixed-grid quality limits are unchanged.
Each catalog's manifest records a restored SHA-256, and the Node regression
suite validates the complete reconstructed GLB bytes in addition to the
compressed payload. Older ordinary gzip GLBs remain supported.


## Cinematic Delve (12.15)
This pass composes existing native models rather than expanding the library. Twelve authored approach motifs use the original collision dimensions; additional districts remain sparse, deterministic and rotationally varied. Material-aware companion ground-cover meshes are instanced and culled on low render quality. The compensated lower camera keeps the original world-to-mechanic projection. Environment and combat-only material treatment uses softer highlight compression and controlled colored edge/bounce. The nearest three real emissive fixtures receive light and a depth-tested halo, while ground cues remain on their independent canvas. Deliberate taller visual silhouettes retain the existing gameplay footprint.

## Woven Signets

This incremental art pass refines the existing three wardrobes rather than adding equipment tiers. All three cloaks carry distinct sculpted and weighted embroidery; the existing 39 slots, 21 hero clips, cloth controls, facial controls and game-facing rig remain. The world atmosphere uses world-locked fragments, reduced-motion sampling and one bounded transparent point draw per biome. Shared image packing (BGL3) removes byte-identical image spans from wrapped BGL2 catalogs and restores them on demand from a single dictionary; every restored GLB is checked against its original SHA-256. The authoring-resolution meshes and layered material maps are preserved. Mobile browser viewport validation is not equivalent to physical-device profiling.

## Verdant Relics

The original packed Overgrowth-Guardians master is refined without rebuilding rigs. The ecological finish retains original pigment variation and bark texture, reshapes optic discs and crown growth, and ray-fits lichen clusters against native loop triangles; their normalized top-four bone weights come from the source triangle's barycentric interpolation. Native validation assigns the actual Blender action slot and confirms distinct evaluated poses for all three guardians. Runtime near meshes preserve fitted growth inside the previous triangle targets, with an optimized far copy. The site-ground fields derive from the same landmark composition frames, and the lighting grade uses the actual world position after instancing and skinning without extra draw calls. Browser/mobile viewport and native validation do not replace physical device profiling.

## Living Visages

The hero face refinement is applied to connected native skin, eye, iris, lash and mouth surfaces; the existing two eye pivots are aligned to the new openings. Cheek plates are reshaped and fitted with individually ray-cast solid metal applique, on the original head rig. The forty-two ordinary creature entries are linked to their encounter appearances; sixteen native creatures have a discovered-only inspection view reusing the existing renderer and independent near-rig pose selection. Browser inspection does not create a new continuous WebGL context, and closes and disposes its temporary image and material resources. Native face deformations are checked directly on evaluated mesh vertices.

## Amber & Ivory

The original six forest and six crypt native masters receive character-specific material treatment, coherent facial reshaping on the Bramble Hound, fitted metal mask ornamentation, weighted shroud stitching, and two further fitted relic details. The new surface geometry follows the original bind meshes, and the armor and elytra relief use barycentric interpolated skin weights. Original action names and near/far core budgets remain. The visual locomotion state belongs to each cloned rig, uses actual world displacement, and resets on rewind, pause or reduced motion; near rigs blend the actual original clips while low-quality and far rigs use direct pose sampling. Attack timing and game state remain independent of presentation.

## Porcelain Crown

The existing Pale Sovereign runtime GLB was losslessly restored from the current shared-image payload and imported into Blender because an editable original sculpt was not available in the tracked source. The new master is art/crypt/native/Pale-Sovereign.blend. Its original 135 joints and three action names are preserved. New porcelain inlays, chest marks and weighted fabric trim use fitted actual bind geometry and barycentric source weights. The source is a native, editable refinement of the runtime model, not the recovered original sculpt history.

## Guardian Oaths

Combat detailed PBR materials retain the authored textures and real lights but blend the surface albedo into broad soft cel-value bands. Slight chromatic shadow separation and a narrow normal-dependent ink edge improve small-silhouette readability, without additional geometry or a second render pass. Equipment inspection retains its previous studio treatment. The optional closer orthographic combat framing applies uniformly to WebGL and the 2D overlay; draw-time viewport extents are restored before any simulation step. The original tactical framing remains the default.

## Artisan's Vigil

The Oathbound-Armory native master retains its original connected glove mesh and rig. The hand finish pass shapes dorsal tendons and knuckles, adds palm flexion creases and natural leather pigment. Three wardrobe sets use 32 fitted, independently weighted surfaces in total, with lower-detail combat meshes and preserved action names. Native validation evaluates deformation at 24 locomotion and attack poses across the kits. Fingertip and handle contact remain areas for further refinement. The existing Fractured-Firmament and Embervault native masters gain original fitted Night Archivist and Firekeeper architectural reliefs and geometry for the celestial ring instrument. Existing landmark footprints, export LOD limits, and gameplay collision rules are retained. Haze uses world-anchored depth-tested instanced geometry, bounded by render quality.

## Mortuary Vesper

The existing Blackglass-Architecture native master retains the original Crypt modules and adds physically fractured effigy surfaces, weathered pigment, moth heraldry, modeled bronze sentinel capitals and actual openwork. Only arch, mausoleum and fallen_effigy runtime modules are replaced; all other runtime landmark geometry and image bytes are verified unchanged. The Oathbound armory contact refinement measures real evaluated glove surfaces on native handle geometry and applies bounded wrist and digit rotations; individual weapon matrices are preserved at every sampled frame. This improves contact substantially without claiming zero interpenetration; shield bracing and secondary hand contact are still under refinement. Subject lighting and stance are render-only apart from recording the already accepted strike bearing. Blade trails use a capped persistent dynamically updated mesh and never modify collision, damage, reach or enemy telegraphs.

## The Armorer’s Discipline

The native armory's original 21 animation clips and primary weapon matrices are preserved. The shield grip uses the evaluated glove surface and mounted endpoints measured on the original shield panel; the compact wrist strap is weighted to the actual hand and shield, retaining its length across native stances, advances and ripostes. The longer greatsword hilt and secondary glaive wrap are real mesh geometry with fitted left-hand rotations; the full glaive thrust deliberately releases and regrips. Small residual interpenetration may persist. Hero locomotion in the runtime uses measured exported GLTF foot positions rather than free-running fixed animation time. The test checks both planted feet and all six weapon styles at multiple speeds and confirms no phase advance during pause, blocked movement or teleports. Terrain pigment is shader-based and does not increase draw count or triangles.

## Ash and Remembrance

Native garment clearance is solved against the real evaluated closed anatomy and armor surfaces, with three successive vector corrections per native frame. All 21 clips, protected body and weapon pose matrices, pinned garment rows, actual embroidery weights and original UVs remain. Some extreme cape/greave intersections may remain; the sampled Wayfarer cape and Oathbound scarves cleared in the standalone review, and the release repeats the full contact audit on its exact armory. Grave markers retain original footprint and all unrelated runtime Crypt modules are independently checked byte-exact by the selective native compositor.

## Ember and Iron

The original six Embervault enemies (emberling, ash imp, slag beetle, soot wisp, furnace hound and obsidian crawler) receive distinct hand-shaped native anatomy, original material atlas, individually articulated rigs and three animations each. A measured distance-based grounded cycle is fitted to the real feet and claws of the five non-floating species. The two LODs are independent exported mesh variants within the same catalog. The four selected Foundry architecture modules are selectively merged, with every unrelated module restored byte-exact. Cinematic framing is visual-only and restores the base simulation viewport after rendering; existing fixed camera choices are retained.

## The Woven Oath

The native armory now includes an additional 44-bone articulated heavy-cloak lattice (193 bones in total), fitted through all 21 clips without changing the original body and weapon rest or pose matrices. 26,664 actual cloak, border and embroidery vertices were reweighted. The actual native contact audit samples 121,044 points with zero detected armor or body penetrations after refinement, down from 98. See art/armory/review-heavy-hem/actual-contact-audit.json for per-panel methods and results. Both deployed mesh tiers retain their original triangle counts.

## Nightglass

The retained 16,280-point craniofacial surface receives coherent fitted orbital and facial refinement, the original ear topology remains intact with sculpted internal cartilage, and 43 original hair surfaces receive individually shaped directional pigment and root treatments. See art/armory/review-anatomy/ for actual native renders and expression validation. Three existing Firmament landmark reliefs are authored in the original editable native source; review-reliefs/ includes before and after evidence. Actual mobile runtime captures of the revised combat lighting are in art/review-mobile/nightglass/. Existing mesh budgets and equipment mounts are preserved.

## Processional Court

Actual native before/after review for the facial anatomy and original Pale Sovereign is in art/armory/review-ink/ and art/crypt/review-forged/. Native shoulder plates replace 72 original isolated ornament islands, while retaining all other geometry and weights, and all three original action clips. Actual mobile runtime review of the tighter landmark composition is in art/review-mobile/processional-sites/.
\n## Firmament

Six existing Astral Rift inhabitants were rebuilt with native sculpt source, custom original material maps, weighted near/far geometry and independent idle/travel/attack animation. The native master and source are retained in art/rift-bestiary/; the actual native renders and phone viewport captures are included there. Four existing woodland stone landmarks retain gameplay bounds while adding closed, BVH-seated ancestral faces and leaf reliefs. The mobile terrain uses finely subdivided world-locked shader vertex displacement and physically aligned normals, with no alteration to the flat gameplay simulation. See art/overgrowth/review-stonework/ and art/review-mobile/terrain-relief/.

## Forged Court

Native armor shoulder sculpt curves and bones are retained in art/armory/forged_shoulders.py, with actual native before/after pose imagery in art/armory/review-forging/. Six exact mobile armor color comparisons are in art/review-mobile/forged-colors/. The native environment scale hierarchy is reviewed in art/review-mobile/monumental-scene/. All unrelated native catalogs retain their decoded SHA-256 digests.\n

## Ashen Oath

Original native waist lattice, shield couture and Ash Imp sculpt scripts and corresponding before/after imagery remain editable in the repository. The waist contact and shield grip audits preserve the prior armory, including 213 native skeletal controls. The equipment angle is reviewed with six real mobile loadouts.


## Cathedral Grove

The native cathedral blade and oak canopy scripts, exact source files and before/after imagery are retained. Mobile review documents both ancient and twisted native proportions, selective occlusion and original foot projection at 320 and 390 pixels.


## Emberlight

Native source Blender masters, before/after renders and measured source audits are retained for the existing adventurer and Furnace Hound. Mobile reviews record actual architectural aspect and arch apertures, coherent fixture lighting, confirmed native hit surfaces and native surface contact patches.


## Soulglass

The revised original staff master and fixed-view before/after renders are retained with the source Blender audit. The Moss Beetle and Wraithwood original-mesh passes preserve their original topology, rig weights where present, UV maps and scene footprint; each has its native source, sculpt and render script, and fixed-view native review audit retained alongside the original assets.


## Ashen Recurve

The original bow, its fitted limb details, and four exact before/after native views and audit are retained with the original armory master.

## The Lantern Grove

The opening illustration and vector lettering are in `assets/ui/`. The native lantern arch, amber emitter and fitted metalwork have matching near and far meshes in the Overgrowth catalog. The four painted environment surfaces and their normal maps are reproducible with `art/overgrowth/pack_lantern_floor.cjs`.

The new Mossling uses its original twelve bones and three actions. The versioned source, near and far checks, and combat and portrait captures are under `art/overgrowth` and `art/review-mobile/mossling-warden`.

The Bone Thrall retains its animation rig. The burial shroud has fitted hip folds, a chest-bound shoulder seam and new metal ornaments. The native pose sweeps are in `art/crypt-bestiary/review-burial-court`. The runtime test independently checks the reduced meshes. These are sampled clearance checks.

Run `node tests/scene-direction.cjs` after building to capture the four regions with the live combat renderer and HUD. Set `SCENE_MOVEMENT=1` to record fixed-step combat frames. The high quality ink pass uses resolved scene depth. Dropping the quality level releases its render target.
