# Embervault guardians

Open `native/Embervault-Guardians.blend` in Blender 5.1. The three armatures
are arranged left to right in the gallery. Their pieces, vertex pigments,
cloth weights, packed surfaces and fifteen actions remain editable. To inspect
a pose, select a rig and unmute one action track in the NLA Editor. The master
uses metres, Z up and −Y forward. The exporter places each actor at the origin
and converts to glTF coordinates.

## Art and animation

* **Cinder Guard** works the stoking line. Five louvres cover the furnace in
  the belly. The needle climbs as the chimney pilots rise and the free hand
  opens. The chipped mallet head travels just above the floor on impact.
* **Ash Knight** carries a curved blade and a heater shield with a continuous
  raised rim. The tail of the plume and the four cape controls lag the body
  during the cut. The two lined panels follow the shoulders at the neck.
* **The Magma Heart** has a suspended crucible, two separate grate controls,
  three independently venting stacks and paired drop hammers. The casting
  die on the underside is visible during the right hammer's windup.

The five clips on each rig are idle, travel, attack, invocation and stagger.
Travel uses a heel correction at every 30 Hz sample. The time of contact is
a property of the animation. Gameplay timing, cast shapes and collision
radii stay in the game.

## Standalone export

Run from the repository root with Blender 5.1, Python 3.13 and the shared
`art/guardians` export tools. Use an empty working directory for the results.
The master check evaluates every frame, verifies the six packed Embervault
textures against their source PNGs, checks limb and cloth clearance and
measures the planted soles. Supplying the output path also exports the GLB.

```sh
mkdir -p /tmp/ember-review
blender --background art/ember-guardians/native/Embervault-Guardians.blend \
  --python-exit-code 1 --python art/ember-guardians/review_native.py \
  -- /tmp/ember-review/emberGuardians.glb
python3 art/guardians/pack_guardians.py \
  /tmp/ember-review/emberGuardians.glb /tmp/ember-review
node tests/ember-guardians.cjs
```

The packer writes a standalone BGL2 stream and the single catalog record.
The Node test reads the installed stream through the game's decoder. It checks
the same geometry after the release pipeline moves image data to the common
dictionary. It also traces the visor sightline at three angles at both detail
levels.

To regenerate the editable source from its component scripts, use the
following command in a disposable Blender session. Omit the species list for
a full build. Appending one or more species identifiers after the directory
is useful for quick studies. Keep all three species in a release.

```sh
blender --background --factory-startup --python-exit-code 1 \
  --python art/ember-guardians/gallery.py -- /tmp/ember-review
```

The master keeps the original pieces. Joining and reduction happen in memory
after the save. Eye slits, hot centers and selected edge highlights are shared
across tiers. The rolled brass edging has separate topology to prevent the
distance mesh from spreading gold over blue-black enamel.

| Actor | Pieces | Bones | Near triangles | Far triangles | Draws per actor |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cinder Guard | 192 | 26 | 25,306 | 12,900 | 8 |
| Ash Knight | 180 | 28 | 28,070 | 14,600 | 8 |
| The Magma Heart | 205 | 24 | 31,940 | 16,798 | 7 |

Both triangle columns include the tier-independent detail once per actor.
The full stream contains 126,602 triangles before the game selects a tier.
