# The Overgrowth — original 3D art source

A dark illustrated woodland, with cute minor creatures contrasted against the
more predatory bramble and root wildlife. These assets are original artwork
created for Idle or Dungeoneer. The included references are direction/material
images, not game renders or borrowed models.

## Editable Blender masters

- `native/Overgrowth-Bestiary.blend`: six separate rigged sculpt collections,
  high-resolution surface meshes, painted pigments, packed materials and
  eighteen named action tracks. The gallery is arranged for inspection.
- `native/Overgrowth-Guardians.blend`: the three existing bosses, high-resolution
  anatomy, individually weighted roots, hands, jaws, canopy and fifteen action
  tracks. The sculpted Elder Grove canopy contains real folded leaf geometry.
- `native/Overgrowth-Landmarks.blend`: twelve editable landmark collections,
  individual molded bark/stone surfaces, sculpted foliage, carved wood cavity,
  root details, growth rings, layered ferns and fungi.

The native files retain the high-resolution meshes. Select a creature's rig and
unmute its named NLA track to review an animation. Runtime geometry is reduced
from these authored surfaces, and the forest uses separate nearby/distance
geometry with shared skin weights, materials, and facial features. The twelve
static landmarks also have nearby and distance geometry. Both distances keep
the crown silhouettes, all 440 stems and all 2,750 oak leaves.

## Export the current woodland

Use the saved landmark master for edits. It contains the hanging acorn,
the copper and jade oak sprays, and four stands of blue-green bracken.
The small ground patches use five fronds from the larger stand. The three
curled fiddleheads appear only on the larger woodland plants.

The current master already includes the edits from `lantern_arch.py`,
`swept_crowns.py` and `moon_bracken.py`. Those scripts each check for a
specific earlier version of the sculpture. Running these one-time edits
again would duplicate geometry, so they reject a finished master.

Use Blender 5 with the glTF exporter, Python with Pillow and NumPy, and
Node 22. From the repository root, export both catalogs together.

```sh
master=art/overgrowth/native/Overgrowth-Landmarks.blend
blender -b "$master" --python-exit-code 1 -P art/overgrowth/export_grove.py -- /tmp/grove
blender -b "$master" --python-exit-code 1 -P art/overgrowth/export_understory.py -- /tmp/understory.glb
python scripts/pack-sculpture.py --add grove /tmp/grove.glb understory /tmp/understory.glb
python scripts/compact-sculpture.py grove understory
python scripts/pack-sculpture-streams.py grove understory
python scripts/share-sculpture-images.py
npm ci
npm run build
node tests/3d-sculpture.cjs
node tests/lantern-arch.cjs
node tests/fern-encounters.cjs
```

The first exporter accepts a path prefix. The second takes a complete
filename. The tests use Chromium through Playwright. Set `FERN_FILM=1`
to capture a fresh first-floor encounter at 12.5 frames per second.
The comparison in `art/review-mobile/bracken/` uses the actual title
button, stock equipment and the default camera. It replays the same
movement and simulation clock before and after the plant edit.

## Original gallery construction

The following historical commands recreate the early gallery. Run them
in a separate working tree because they replace the current game assets.

```sh
python art/overgrowth/make_materials.py art/overgrowth/reference/material-source.png art/overgrowth/materials
blender -b -P art/overgrowth/export_creatures.py -- /tmp/overgrowth-creatures
blender -b -P art/overgrowth/export_grove.py -- /tmp/overgrowth-grove
blender -b -P art/overgrowth/guardians/export_guardians.py -- /tmp/overgrowth-guardians
python scripts/pack-sculpture.py --add forest /tmp/overgrowth-creatures.glb grove /tmp/overgrowth-grove.glb guardians /tmp/overgrowth-guardians.glb
blender -b art/overgrowth/native/Overgrowth-Landmarks.blend -P art/overgrowth/export_understory.py -- /tmp/understory.glb
python scripts/pack-sculpture.py --add understory /tmp/understory.glb
python art/overgrowth/make_floor.py art/overgrowth/reference/woodland-surface-source.png assets/sculpture
npm run build
```

The three exporter scripts save a high-resolution master and a game-space GLB with
all modules at origin. `arrange_master.py` creates the arranged, packed native
gallery copies. The `assets/sculpture/manifest.json` receipt verifies the
actual compressed runtime GLBs. Blender master files and references are not part
of the browser ZIP and are not loaded by the game.

All scenery is strictly visual; obstacle positions, sizes, hitboxes, enemy
species/behavior, progression, and loot continue to come from the existing game.

The Amberwood Path pass uses a new, original 2×2 brush-painted surface atlas (the earlier atlas remains in the reference folder), distinct terrain blending and actual low-height understory mesh instances. The understory exporter reduces each constituent shape from the landmark master without replacing its detailed authored contour.

The 12.10 terrain pass reduces the scale of the surface tiles, removes mirrored seams with a periodic boundary solve, and uses the same gentler warped UVs for color and relief. Instanced ferns and mushrooms occupy slightly more of the banks while remaining under the low-height dressing budget.

## The lantern gate

The first shrine has a pointed arch built from individual limestone
wedges. Maple roots cross a chipped step and find a way through a
split in the masonry. A small brass acorn hangs from interlocking links.
Its luminous glass supplies the existing fixture light. The two torn
pennants have separate folded front and back surfaces with a narrow hem.

The original Overgrowth bark and stone maps follow the grain of these
surfaces. The carved frame has a separate detail budget from the cloth
and hanging glass so the latter survive in the distant mesh. The native
master includes the rebuilt gate. To regenerate it, use Blender 5.1 and
save to a second master file. The selective packer verifies all eleven
neighboring landmark modules byte for byte.

```sh
blender -b art/overgrowth/native/Overgrowth-Landmarks.blend -P art/overgrowth/lantern_gate.py -- /tmp/gate.blend /tmp/gate.glb
python3 scripts/merge-static-sculpture.py grove /tmp/gate.glb weathered_shrine
python3 scripts/pack-sculpture-streams.py grove
node tests/scarlet-vow.cjs
```

The test restores the packed model. It checks the original extents,
material and triangle counts, and sightlines to the lamp and both flags
at each authored approach angle.
