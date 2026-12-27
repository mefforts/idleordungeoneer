# Blackglass sentries

Both sentries share smoke-stained ivory, hammered gilt, mourning velvet and the light of a funeral lantern. Their materials use the linear Pigment layer on each sculpted mesh. There are no external image files to collect.

- **Crypt Keeper** carries the funeral bell that once rang at the city gate. His left arm sweeps the crooked snath through a low, broad arc. His empty robe hangs from his hips and the train has its own additional delayed joint. The clapper, jaw and scythe pennant follow the stroke.
- **Spectral Knight** wears a broken lodestar over the slit of his sallet. The diamond beneath his gorget carries its missing light. He plants his weight into a direct thrust, returns to guard and opens his free hand to invoke the star. His fingers, cloth edges, crystal and spear tassels have independent controls.

## Native files

Requires Blender 5.1, zstd, Python with NumPy and zstandard 0.25.0, the regional guardian tools and the Overgrowth sculpt kit. Use the repository root for the commands below. The master preserves all 398 skinned parts in two collections, with object origins on the foot axis. The export joins and reduces geometry in the working scene. Always keep the master intact when exporting.

```sh
mkdir -p build/crypt/raw build/crypt/native build/crypt/packed
blender -b --factory-startup --python-exit-code 1 -P art/guardians/crypt_guardians.py -- build/crypt/raw
python scripts/portable-gallery.py build/crypt/raw/Blackglass-Sentries.blend build/crypt/native/Blackglass-Sentries.blend
blender -b build/crypt/native/Blackglass-Sentries.blend --python-exit-code 1 -P art/guardians/crypt_reload.py -- build/crypt/native
python art/guardians/pack_guardians.py build/crypt/native/cryptGuardians.glb build/crypt/packed
```

To export an edited copy of the native file, run only the last two commands with the path to the updated, portable master. If new joints or separate mesh pieces are added, update the topology expectations in `crypt_reload.py` after reviewing them.

## Validation and review

The reusable check in `crypt_fit.py` samples the editable armatures on every authored frame. It measures loop closure, silhouette floor clearance, blade motion, edge bounds at 80% of attack, and BVH intersections of the weapon with selected body and armor surfaces. It also measures motion of the Knight's planted soles during stationary actions and checks whether the Keeper's bell separates from its handle. It does not prove against all possible intersections between interpolated frames or independently simplified surfaces.

Each actor has idle, travel, attack, invocation and stagger actions at 30 frames per second. The action name begins with the actor ID and a bullet separator. Blender coordinates use forward −Y and up +Z. In glTF, the face and eye layer stays present at both distances. Switch only the two meshes with `sculpture_lod` set to `near` or `far`.

To render the same reduced surfaces in the studio, use either `crypt_keeper` or `spectral_knight` for `DUSK_RIG` and either `near` or `far` for `DUSK_LOD`. Omitting the latter shows the editable sculpt.

```sh
DUSK_RIG=spectral_knight DUSK_LOD=near DUSK_VIEWS=front,turn,face,phone,march,tell,strike,rite,stagger \
  blender -b art/guardians/native/Blackglass-Sentries.blend --python-exit-code 1 -P art/guardians/crypt_review.py -- build/crypt/review
```
