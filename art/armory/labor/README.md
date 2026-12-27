# Iron Vigil workshop tools

The armory remains the source for all original combat clips and wearable meshes. This add-on contains a separate control rig with two labor actions, a fitted stone pick and a cross-peen hammer. Bindings are in meters. Positive Y is the shaft and positive Z the striking direction in the local frame of weapon.R.

Run against a clean original Armory scene with Blender 5.1.2.

```sh
blender -b art/armory/native/Oathbound-Armory.blend -t 4 --python-exit-code 1 -P art/armory/labor/labor_bake.py -- /tmp/iron-vigil
blender -b art/armory/native/Oathbound-Armory.blend -t 4 --python-exit-code 1 -P art/armory/labor/labor_review.py -- /tmp/iron-vigil
```

The first command writes the standalone add-on library, compact generated catalog and source audit into the destination. The second appends the two tools and work clips to an unsaved hero scene and renders seven native views. The two original work actions each have 65 frames, with impact on frame 41. Change the active NLA strip and matching tool visibility to inspect the other action.

The game reads only `src/labor-catalog.js` and `src/labor-sculpture.js`. Add them to the normal source list if integrating this branch. Use a dedicated clone created with `d3SculptureHero(d3HeroSpec(data),true)`, choose a uniform scale, then call `d3LaborPose(actor,kind,phase)` with `mine` or `forge` and a normalized visual phase. The returned `tip` child gives the contact marker in world space via `getWorldPosition`. Impact phase is 0.625. Call `d3LaborDispose(actor)` before disposing the sculpture. The work cycles do not grant resources or change progress.

`CHROMIUM_PATH=/path/to/chromium node tests/labor-sculpture.cjs` exercises both actions on four outfits. It checks the working edges, planted boots and two-handed alignment at 129 phases. Pose coverage is sampled. The diagnostic does not guarantee absence of every cloth or finger intersection.
