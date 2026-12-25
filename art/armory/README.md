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
