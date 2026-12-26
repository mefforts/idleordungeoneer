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
geometry with shared skin weights, materials, and facial features. All twelve static landmarks also have real distance meshes derived from the same authoring surface; broad canopy layers use an interleaved leaf sample. Run `blender -b art/overgrowth/native/Overgrowth-Landmarks.blend -P art/overgrowth/export_grove.py -- /tmp/overgrowth-grove` to rebuild those existing meshes directly from their editable gallery master.

## Recreate

Requires Blender 4.3+, Python with Pillow and NumPy. From the repository root:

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
