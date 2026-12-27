# Lantern Parry

This action uses the same Oathbound armature as Ash Fall. The leading boot stays planted while the right shoulder carries the blade across the chest. The elbow follows the grip through the bind and recovery. The solver in [lantern_pose.py](lantern_pose.py) searches for a comfortable wrist angle around the long axis of the blade and uses the existing fitted fingers and cloth chains.

## Rebuild

From the repository root, launch Blender 5.1 in background mode with a fresh output directory.

```sh
blender -b art/armory/native/Oathbound-Armory.blend --python-exit-code 1 --python art/armory/parry/lantern_bake.py -- build/parry
```

The script writes the appendable Blender action, a measurement report and a compact JavaScript table. The native file remains untouched. Compare the report with [audit.json](audit.json) and the generated tracks with [the runtime data](../../../src/lantern-motion.js). Distances in the report use Blender meters. The original mesh is shared by both render densities.

## Timing

The 65 samples describe a full lift, bind and recovery. The combat renderer can pause in guard until an impact, give at the wrist on a catch and blend back to the stance. Attack cues, live swings, an actual step, and dash movement take priority. The clip is installed on a rig the first time it needs it.

The action is visual only. [The encounter code](../../../src/lantern-parry.js) checks one direct impact in the 300 ms interval. [The native regression](../../../tests/native-parry.cjs) drives a hostile projectile, a touch event and an actual sword attack using a fixed battle clock.
