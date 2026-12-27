# Fractured Firmament — original Rift landmark library

The **native/Fractured-Firmament.blend** master contains the twelve existing
Rift landmarks and six small ground details. The original art direction and
painted surface-grain atlases are in the reference directory; none of the
concept images are used as a game backdrop. Sculpted crystal facets carry
longitudinal material variation and fine grain, rather than arbitrary
triangle colors. The open geode has an actual interior cavity. Observatory
arches and rails have true openings and chiseled parts; the armillary
has actual band thickness, graduated rim geometry, pivot hardware and
a suspended quartz core. Crescent sculptures have non-flat cratered relief,
real openings, separate fractured pieces and fitted silver borders.

The native gallery preserves separate editable parts. The static game
export merges each sculpture by material and includes a physically
reduced distance mesh. Tiny ground fragments are instanced and remain
render-only. A few floating quartz ornaments deliberately represent
the Rift's anomalous gravity, not collidable objects.

## Recreate

From the repository root with Blender 4.3+, Python, Pillow and NumPy:

```sh
python3 art/firmament/make_surfaces.py art/firmament/reference/firmament-surface-source.png /tmp/firmament-maps art/firmament/reference/firmament-grain-source.png
blender -b -P art/firmament/firmament.py -- /tmp/firmament-maps/materials /tmp/Fractured-Firmament.blend /tmp/firmament.glb
python3 scripts/pack-sculpture.py --add rift /tmp/firmament.glb
python3 scripts/compact-sculpture.py rift
```

To re-export the saved editable master without regenerating the sculpt:

```sh
blender -b art/firmament/native/Fractured-Firmament.blend -P art/firmament/export_firmament.py -- /tmp/firmament.glb
```

Copy the eight `rift-*.jpg` floor and normal files from the map directory
into `assets/sculpture/`, then run `npm run build` and the sculpture and
terrain validation scripts. `review.py` renders the actual native modules
from consistent studio views. The authored source is deliberately separate
from the standalone game download. Geometry, original collision footprints,
combat simulation, and save progression remain distinct.

## Nightglass astronomical relief

The original obelisk, star dais and broken bridge receive individually designed fitted cast astronomical symbols, oxidized metal and chiselled stone details. The source is astral_relief_finish.py and review-reliefs/ documents the reviewed geometry and preserved footprints.

## The last astronomer

The armillary rests in a broken colossus hand. Fitted bronze pins bind
the major cracks, and the old meridian scale breaks at its eastern
quadrant. The copper ecliptic passes around the crystal. Only the cut
heart and its small caustics emit light. Both tiers use the same five
materials, with pigment on the geometry. The cold source in the scene
follows the measured center of the luminous surfaces.

The saved master already contains the hand. Blender 5.1 can regenerate
this single sculpture from either the original gallery or the updated
one. The authoring script replaces the parts under the existing armillary
root and fits the previous gallery bounds. Use a separate output master
for comparison before adopting it. These commands replace only the
armillary module in the runtime catalog and check its projected openings.

```sh
blender -b art/firmament/native/Fractured-Firmament.blend -P art/firmament/last_astronomer.py -- /tmp/astronomer.blend /tmp/astronomer.glb
python3 scripts/merge-static-sculpture.py rift /tmp/astronomer.glb armillary
python3 scripts/pack-sculpture-streams.py rift
node tests/sidereal-relic.cjs
```

The selective packer compares all seventeen other modules byte for
byte. The test restores the shipped catalog, checks the original
visual bounds and mobile budgets, then casts orthographic rays into
the two triangle meshes at the three site angles.
