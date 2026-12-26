# Oathbound armory — native source

The source master `native/Oathbound-Armory.blend` contains the original 3 wardrobe sets, 39 modular armor slots, painted face and hands, 6 authored weapon styles, and their editable rig. This pass adds a genuine laminated recurve bow (limbs, tips, nock and arrow weighted to six joints), sharpened blade profiles with actual fuller geometry, refined shield/shaft hardware, and 15 separate weapon stance/locomotion/attack clips. All new motions include a seven-panel cloth solve baked to the existing skeletal fabric controls. The bow no longer uses a classic renderer mesh. The three original headwear models have been replaced with a tailored stitched hood and fitted fringe, and individually forged Oathbound/Riftwarden open-face helmets. All six boot slots retain the original rig with new molded leather foot forms, layered soles, calf folds, greaves, real overlapping armored sabatons and fastening hardware. Combat still owns all actual projectile physics and timing; the nocked-arrow mesh is visual only.

The source tools below are included to explain/reproduce the incremental authoring pass on the preceding Oathbound native master:
```
blender -b Oathbound-Sculpture.blend -P weapon_sculpt.py -- armory-geometry.blend
blender -b armory-geometry.blend -P weapon_motion.py -- armory-motion.blend
blender -b armory-motion.blend -P cloth_rebake.py -- armory-cloth.blend
blender -b armory-cloth.blend -P headgear.py -- armory-headwear.blend
blender -b armory-headwear.blend -P boots.py -- armory-wardrobe.blend
blender -b armory-wardrobe.blend -P finalize_native.py -- native/Oathbound-Armory.blend
blender -b native/Oathbound-Armory.blend -P export_armory.py -- hero.glb
python ../../scripts/pack-sculpture.py --add hero hero.glb
```

The native master retains original sculpt density, textured materials and editable controls. The browser asset is draw-call batched by slot and material with lighter geometry; the game embeds that compressed GLB. The armory action review images use the earlier completed motion/cloth pass; the headwear and footwear review images use the final refined wardrobe geometry. They are actual Blender renders of authored poses, not generated concepts. They use a neutral stage rather than the gameplay camera.

The expression pass adds eight independently weighted joints fitted to the actual orbital loops, brows and mouth corners; `face_rig.py` reproduces that incremental step on the 12.7 master. The four face review PNGs are neutral, blink, focused and asymmetric wince poses on the editable model. The browser uses the existing skin upload for timed blinking and combat expression; reduced motion holds the facial rig still.

## Sculpted Visage (12.10)

The existing connected facial skin is mapped and locally relaxed in bind space, with coherent fitted feature transfer. The original rig, eye sockets, mouth controls, costume joints and facial animations remain editable. The hair locks have refined sculpt cross-sections, fine longitudinal grooves and varied pigment, with a subdued undercut; the neck and helix contours are reworked. The same base torso, sleeves and trousers are subdivided at authoring resolution; irregular joint compression folds are modeled into the cloth. Original painted surface swatches replace the prior material maps without changing slot IDs. The revision can be reproduced starting from the **12.8/12.9 native master**, rather than rerunning on the already refined 12.10 file:

```sh
blender -b PREVIOUS-Oathbound-Armory.blend -P face_refine.py -- refined.blend
python make_materials.py reference/armory-surface-source.png /tmp/armory-maps
blender -b refined.blend -P material_refine.py -- /tmp/armory-maps tailored.blend
blender -b tailored.blend -P finalize_native.py -- native/Oathbound-Armory.blend
blender -b native/Oathbound-Armory.blend -P export_armory.py -- hero.glb
blender -b native/Oathbound-Armory.blend -P export_armory.py -- heroCombat.glb --combat
python ../../scripts/pack-sculpture.py --add hero hero.glb heroCombat heroCombat.glb
```

The combat export reduces each original constituent individually before batching; the high-resolution inspection export preserves additional cast surface detail. Both retain the 39 slots, same skinned rig, 21 clips, and eight weighted facial controls. Combat clip blending is visual and simulation-clock driven, with interrupted transitions retaining the current pose weights and pause/reduced motion using deterministic direct sampling. The illustration `reference/visage-direction.png` is an original concept target, not a game screenshot; the refined review PNGs are renders of the actual native model.

## Woven Signets (12.16.1)

From the previous 12.16.0 native master, the incremental studio pass is:

```sh
blender -b PREVIOUS-Oathbound-Armory.blend -P plate_refine.py -- plate.blend
blender -b plate.blend -P tailoring_refine.py -- tailored.blend
blender -b tailored.blend -P validate_tailoring.py
blender -b tailored.blend -P finalize_native.py -- native/Oathbound-Armory.blend
blender -b native/Oathbound-Armory.blend -P export_armory.py -- hero.glb
blender -b native/Oathbound-Armory.blend -P export_armory.py -- heroCombat.glb --combat
```

Conforming breastplate relief is ray-fitted to the original connected cuirass. Closed, layered pauldrons retain the original upper-arm bones; the cloaks have actual raised thread meshes with UV-sampled positions and normalized original cloth weights. Native pose checks measure the thread-to-cloth distance against the evaluated cape in eighteen locomotion and weapon poses. The full inspection export preserves additional embroidery geometry while the combat export keeps its original slot and frame-budget strategy.

## The Woven Oath heavy tailoring

The editable native master includes the fitted heavy-cloak lattice. hem_refine.py builds and validates the 44 additional controls, 35 lower corrective controls and original skin/metal attachment registration. The before-and-after native render set and detailed contact audit are in review-heavy-hem/. The extra bones are exported with the original 21 clips; geometry budgets and simulation remain unchanged.

## Nightglass facial anatomy

cartilage_finish.py preserves the exact original connected head topology and expression weights, and the fitted 193-bone rig. review-anatomy/anatomy-audit.json records native geometry and independent expression validation. The ear retains its original outer boundary and attachment with a small true surface cartilage relief.
