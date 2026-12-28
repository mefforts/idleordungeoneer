# Wayfarer elbow guards

The elbow guard lives in each Wayfarer hand slot. It cups the outside
of the joint and drops away over the inside of the arm. A padded gusset
follows the upper arm at one end and the forearm at the other. Its
folds share the two weights through the bend.
The double return along the guard shows leather thickness. Two domed
brass rivets hold the side flats.

The existing leather bracer, wrist binding, glove and plates are separate
pieces. Their native meshes stay intact, as do the skin, hands and
animation channels. Both guards use the armory's existing painted leather
and brass materials.

At play distance each bracer uses its own simplified mesh. This matters
most when a bent elbow fills the workshop frame. The exporter traces
21 continuous rings from the turned edge inside the undersleeve to
the wrist. The three angled straps and their brass edges share positions
and weights with the leather beneath them. This gives the guard a
400-triangle budget including the shaft and both edges of every strap.
The compact build runs only inside the export session. Rebuild with
this script to preserve that detail whenever replacing the hand slots.

## Reproduce

Use the Winter Crest master before the elbow fitting, the matching
armory catalogs and a matching standalone game with the fitted graver
and brass bail. The tools use Python 3.13, bpy 5.1.2, NumPy, Python
zstandard 0.25.0 and the zstd command. Browser checks also use the
repository's Node dependencies and Chromium.

```sh
python art/armory/elbow/build.py build/elbow
node tests/elbow-review.cjs build/elbow
```

The bake checks both hero tiers, their existing materials, textures,
shared images, bind matrices and clips. It requires the other 46 slot
records to remain intact. The two hand slots are simplified within the
same combat budgets. The comparison substitutes both rebuilt catalogs
in its local HTML response. Inspect the workshop on a phone, both sides
of the bent arm and the extended arm in the fitting room. The wrist and
tool must stay registered through the whole movement.

## Measure the bend

```sh
OPENBLAS_NUM_THREADS=1 python art/armory/elbow/probe.py build/elbow --step 4
OPENBLAS_NUM_THREADS=1 python art/armory/warding/sleeve_probe.py --assets build/elbow/assets/sculpture --armory build/elbow/native/Oathbound-Armory.blend --step 1
```

The first check samples five rays into each bent elbow across the
available actions. It measures the outside of the hand slot. A short
ray can pass through cloth, which occupies a different slot. Inspect
the corresponding poses. The second check measures the two hands and
tool against the fitted inscription action. Its nine contact counts
exclude the intended grasp of the handle and graver.

## Reviewed fit

Each packed combat hand has 574 triangles including the glove. The
front of the inscription scene draws 34,346 triangles in 78 calls.
The previous doublet drew 34,474 triangles in 78 calls. The bake
preserves all 21 armory clips, the 213-joint rig and the image library.

In the 129-frame inscription, both tiers cleared all nine tracked
contact pairs. Across 765 sampled bends, no outside ray extended
past 65 mm. The central ray hit the guard inside 32 mm in 61 compact
and 111 detailed samples. The blue undersleeve remains visible through
the open side of the cup. At extreme close range its edge is slightly
uneven in the workshop pose.

## Install

Keep the cleaned file in `build/elbow/native`. Install that file and
the complete `hero.glb.gz` and `heroCombat.glb.gz` catalogs from
`build/elbow/assets/sculpture`. Merge only those two hero records from
the generated manifest. Preserve the other installed records and shared
image dictionary. Rebuild the game with the updated catalogs. The files
`raw/hero.glb` and `raw/heroCombat.glb` are two-slot fragments for
assembly. After installation run `python scripts/audit-native-release.py`.
