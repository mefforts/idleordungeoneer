# Adaptive Ash Fall contact

The helper uses the existing Ash Fall attachment. Install `d3SwordWatch(root)` and `d3SwordCut(root)` when creating the hero. The reach layer needs no extra native asset or creation hook.

## Timing

During a live sword cue, keep the base mixer on the guard or grounded gait and align the body to the cue bearing. After base pose sampling, before the face controls, call `d3SwordContact(root,cue,player,moving)`. Outside the window, pass a null cue to release any values left by the preceding frame. Let death, dash and reduced motion take precedence.

The cue contains the target position `x,y`, `radius`, model `height` in world units, aim `angle` and signed `seconds`. The first preparatory key is at +0.16625. Zero passes the steel through the target on the real hit tick. The return ends at −0.21375. The runtime controller owns target prediction, the existing attack timer and all gameplay. A missing preparatory sample does not postpone the hit.

## Motion

The same 65-key cut supplies both poses. Standing keeps the loaded front and rear soles anchored while a second two-link solve shifts the hips toward distant targets. Walking preserves the original ankle tracks and transfers the cut to the spine and arms. A short blend prevents the hips snapping on a sudden stop. Each arm adjustment rotates the whole downstream chain so the hilt and fingers stay together. The farthest blades can still fall short on the compressed depth axis. The simulation's original attack distance remains authoritative.

## Review

Run `node tests/sword-native-contact.cjs`. It measures standing and walking sweeps, a start and stop during the strike, release against an untouched copy of the actor, and true skinned sword-to-triangle intersections for six Forest species across eight bearings at three distances. The probe begins at the physical guard, before the decorative ribbon's inset start.
