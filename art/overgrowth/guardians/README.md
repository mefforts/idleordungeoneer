# The Elder’s heartwood

The editable gallery is `art/overgrowth/native/Overgrowth-Guardians.blend`.
The Root Sentinel, Bramble Warden and Elder retain their individual rigs,
skin bindings and five actions each. To polish a leaf or a face, work on
the corresponding named pieces of the Elder in the gallery and export in
native mode. The face follows the head, the acorn lantern follows the spine
and the red silk and maple blades follow the crown.

From the repository root with Blender 5.1.2, Python with NumPy and Node
installed, run the following commands.

```sh
blender -b art/overgrowth/native/Overgrowth-Guardians.blend --python-exit-code 1 -P art/overgrowth/guardians/export_guardians.py -- /tmp/guardians --native
python art/overgrowth/guardians/pack_heartwood.py /tmp/guardians.glb
node tests/heartwood.cjs
```

The packer reads the existing guardian catalog and updates only the five
Elder geometry bindings. It preserves the texture dictionary, original
animations, skin matrices and the two other creatures. It checks that
material slots, bone order and attribute layout are compatible. The old
glTF shares eye index buffers across the three guardians. Shared accessors
are split before updating the Elder.

Each maple leaf has twelve edge vertices and a raised fold. Keep pairs of
primary and secondary blades together when editing the canopy. The near
mesh retains both, and the distance mesh retains the first of each pair.
Changing the full bounds changes the scale of the rendered guardian.

## Reconstructing the carving

`heartwood.py` records the one-time carving pass. It applies to the earlier
version 3 gallery with the original green Elder. It refuses to carve an
already revised master. To replay that step into a separate file, run the
following against a copy of the earlier gallery.

```sh
blender -b /tmp/original-guardians.blend --python-exit-code 1 -P art/overgrowth/guardians/heartwood.py -- /tmp/heartwood.blend
```

## The Spring Watch

The first guardian bears a fresh seed inside a green husk. The wet eyes,
carved visor and small sprout fans use the same geometry on the boss and
on its smaller elite echo. The larger wood surfaces still have two levels
of detail. Keep the antler tips clear of the eyes at the overhead camera.

After the native export above, update the Root Sentinel on its own with
the following commands. The default packer invocation still edits only
the Elder. When both sculptures have changed, run both packing commands
on the same export before running the tests.

```sh
python art/overgrowth/guardians/pack_heartwood.py /tmp/guardians.glb root_sentinel
node tests/heartwood.cjs
```

`spring_watch.py` records the one-time carving of the Sentinel using the
gallery immediately after the Elder pass. As with `heartwood.py`, pass
a separate output filename after the Blender argument separator.

## The Bramble Warden

The middle guardian keeps the low stance, old forked thorns and tail,
with a swept mask and layered bramble scales on three separate controls.
The small plates along its cheeks follow the skull. The ruff follows the
neck, and the lower mantle and brass yoke sit on the body. The two rows
of teeth must stay split between the original head and jaw bones.

For the Warden, apply the following commands to the native gallery export.

```sh
python art/overgrowth/guardians/pack_heartwood.py /tmp/guardians.glb bramble_warden
node tests/heartwood.cjs
```

`briar_mane.py` records the one-time carving pass on the gallery following
the Spring Watch changes. The packed Blender gallery is the master to edit
for later changes.
