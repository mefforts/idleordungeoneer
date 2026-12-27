# Ash Fall

A one-handed low cut for the Oathbound native rig. Append the Blender action to the original armature to inspect the keys. The sword winds up on the weapon side as the leading leg steps forward. The hips drop and turn, the cutting edge traverses the line of aim, then the arm and scarf follow through. The closing grip and footing return to the first Ash Branch guard.

## Runtime

Include `src/sword-cut.js` with the combat scripts. In `d3SculptureHero` attach `d3SwordCut(root)` just after `d3SwordWatch(root)` before returning the new actor. This replaces the mixer's `crescent slash` entry on that clone. The GLTF retains all original motions. Other weapons, the strike timer, the hit rules and both workshop tools keep their existing behavior.

Use the normal 380 ms attack timer. At phase `28 / 64`, 166.25 ms after the start, the edge passes the aim ray. The leading foot is planted across contact while the rear ankle stays pinned. Close targets meet the upper part of the blade. At radius 62 from the hero's feet, the lateral edge is about 29 world units high and the point is about 10 high. The ground projection shortens the visual reach along the depth axis. Damage and target selection still follow the simulation.

## Rebuild

Use Blender 5.1 with the approved fitted master open. Run `ash_bake.py` and then `ash_review.py` with the same output directory after `--`. The solver uses the neighboring `watch` and `labor` scripts for the stance, grip and limb proportions. The `PATH` samples retain the authored hand positions, blade angles and elbow guides before the playback curve. Each pose re-solves the original limb lengths. The hem above the bent thigh has an independent knee curve. The scarf and cloak use a delay that increases along their lengths.

The output includes the appendable action and a compact runtime attachment generated from the `cut_player.js` template. The original armory file is read-only during the bake.

## Checks

`node tests/sword-cut.cjs` verifies 129 phases on four wardrobes at both detail levels. It checks the grounded ankles, twelve grip joints, wrist angles, guard continuity, both workshop poses and the active crossfade. The mobile test samples the actual skinned blade under eight aim bearings and checks 30 and 60 fps travel against the trail reset distance. Run `node tests/sword-watch.cjs` and `node tests/blade-motion-trails.cjs` alongside it after integrating the attachment.
