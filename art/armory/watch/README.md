# Ash Branch

A one-handed sword idle action for the original Oathbound armature. The single-action Blender library can be appended to the dressed hero for inspection. Both detail levels use the same 65 samples and 173 property channels. The animation lasts eight thirds of a second and loops with both boots planted.

## Attachment

Include `src/sword-watch.js` with the combat scripts. At the end of `d3SculptureHero`, before returning the new root, call `d3SwordWatch(root)`. The function installs the action once per mixer under the existing `drawn weapon` key. The GLTF tracks and the other twenty action entries are preserved. The existing controller chooses the inspection frame and transitions into travel, attack, recovery or work. No action is replaced while a workshop or another live clip owns the actor.

## Rebuild

Use Blender with the original 213-bone Oathbound master open. Run `sword_bake.py` with an output directory after `--`, then `sword_review.py` with the same path. The authoring solver imports the original finger grip and bone lengths from the sibling `labor/labor_motion.py` module. The native file and generated JS are disposable exports. The source master is left untouched. `watch_player.js` is the decoder template. Its marker is replaced at bake time.

## Checks

Run `node tests/sword-watch.cjs` in the normal browser harness. The test samples 129 instants on four wardrobe choices at both detail levels, checks that the sword stays in the glove, measures planted feet, verifies the travel transition, then checks the actual pick and hammer contact points and the return to the original armed loadout.

