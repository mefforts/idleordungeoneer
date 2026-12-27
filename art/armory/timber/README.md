# Timber Stations

These two tools and gestures run on the original 213-bone Iron Vigil rig. The source is an independent Blender library. Its two actions and tools are separate from the combat catalog, workshop and wardrobe. `station_bake.py` provides the shared native library writer and compact encoder for additional workshop poses.

Use the repository root, Blender 5, Python with zstd and the installed project Node dependencies.

```sh
mkdir -p build/timber/raw build/timber
blender -b art/armory/labor/Iron-Vigil.blend --python-exit-code 1 -P art/armory/timber/timber_bake.py -- build/timber/raw
python scripts/portable-gallery.py build/timber/raw/Timber-Stations.blend build/timber/Timber-Stations.blend
blender -b art/armory/native/Oathbound-Armory.blend --python-exit-code 1 -P art/armory/timber/timber_review.py -- build/timber
TIMBER_CATALOG=build/timber/raw/timber-catalog.js node art/armory/timber/timber_check.cjs heroCombat
TIMBER_CATALOG=build/timber/raw/timber-catalog.js node art/armory/timber/timber_check.cjs hero
```

The preview links the cleaned tools and actions onto the original armature for review. Its temporary wood cylinder and shaft are registration guides. The game supplies the complete working surfaces. `TIMBER_VIEWS` can restrict the stills to a comma-separated selection such as `wood-raise,wood-split,fletch-hold,fletch-peel`.

## Registration

All contact vectors are in unscaled, Y-up hero space. Apply the same root orientation as the hero to both the workpiece and its guide vectors. The tool mesh stays on the right weapon socket. The animation is normalized to one cycle and game rewards remain independent.

- `wood` commits the hips and then the torso, slides the leading hand down the ash shaft, bites at phase 0.625 and rebounds around the same location. The whole edge is curved to land on the marked tangent first. The fast swing uses half-frame keys to maintain both grips through interpolation.
- `fletch` keeps the offhand and shaft fixed. The tool rests against the upper surface at 0.3125, peels to its end at 0.6875, then clears the shaft on the return. During the cut, interpolate the two contact points using cubic smoothstep. The tangent and normal give the knife plane. The grip and shaft axis mark the cradle.

The decoded pose audit samples each tool at 257 phases on each actual hero skeleton. It checks steady soles, right-hand edge position and left-hand registration. It also checks the knife orientation during contact. All material pigments are embedded in the vertex stream. No images or additional materials are requested.
