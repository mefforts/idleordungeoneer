# Salvage Stations

Three gestures, three tools and one additive library use the original Iron Vigil armature. These clothes and hand poses share the hero's existing skeleton. The mattock, restoration fan and facet chisel use vertex pigments and two material groups each. The art contains no gameplay timers, reward logic or new textures.

## Rebuild

The release build uses Python 3.13 with bpy 5.1.2, zstandard 0.25.0, NumPy and the project Node dependencies. From the repository root, run `python art/armory/salvage/build.py build/salvage`. The output includes the portable master, motion audit and runtime catalog. The individual Blender commands below are also available for inspection. The workshop scripts import the armory labor helpers and the shared writer from Timber Stations.

```sh
mkdir -p build/salvage/raw build/salvage
blender -b art/armory/labor/Iron-Vigil.blend --python-exit-code 1 -P art/armory/salvage/salvage_bake.py -- build/salvage/raw
python scripts/portable-gallery.py build/salvage/raw/Salvage-Stations.blend build/salvage/Salvage-Stations.blend
blender -b art/armory/native/Oathbound-Armory.blend --python-exit-code 1 -P art/armory/salvage/salvage_review.py -- build/salvage
SALVAGE_CATALOG=build/salvage/raw/salvage-catalog.js node art/armory/salvage/salvage_check.cjs heroCombat
SALVAGE_CATALOG=build/salvage/raw/salvage-catalog.js node art/armory/salvage/salvage_check.cjs hero
```

The review links the cleaned assets into an unsaved copy of the modular armory. The colored guides for each tool are temporary. All actual workpieces come from the game. Use `SALVAGE_VIEWS=scavenge-draw,clean-face,polish-edge` for three representative stills. The Node audit checks actual skinned vertices and may take several minutes on the high-resolution rig.

## Contact frames

Read `D3_SALVAGE_CATALOG[kind].contact` on the existing unscaled Y-up hero root. In each record the frame origin denotes a point on the target surface or the origin of the working face. The tool is bound to the right hand. Use the left hand's guide for the workpiece. Angles are radians. All movement phases lie between zero and one, with a continuous return over the loop seam. Use cubic smoothstep on each interval and clamp the result.

### Scavenging

Apply `scavenge` to Relic Fragments, Ancient Salvage and Enchanted Salvage. The hero lowers the right knee, plants the left boot and trailing toe and works with the mattock. Its edge lands at phase 0.5 and pulls through the soil to 0.6875. The two `points` are in hero space.

A hanging relic uses the center of its grip as a pivot. The horizontal bar runs along local +X. Its face looks along +Z and its weight hangs below the grip along −Y. From the three `relic.phases` derive a smoothstep rise followed by a smoothstep return. Move from `relic.fromPoint` to `relic.toPoint` by that fraction. Set the rotating group's YXZ Euler angles to X equal to `relic.tilt` times the same fraction, Y equal to `relic.yaw`, and Z equal to zero.

### Restoration

Apply `clean` to Relic Prospecting, Salvage Cleaning, Enchanted Restoration, Garnet Prospecting and Sapphire Prospecting. Use the correct material for the selected skill. The gripped shard has its local front face in the XY plane. Its center is on Z zero, and its face looks toward +Z. `shard.grip` and `shard.axis` locate and orient the grip relative to that face.

The fan makes two separate passes between pairs 0–1 and 2–3 of `pointsUV` at the matching `phases`. The fan lifts clear of the surface between passes. To display the cleaned resource, use `shard.phases` with phase values below 0.125 advanced by one. Interpolate the origin from `shard.fromPoint` to `shard.toPoint` and back. Set YXZ rotation X to `shard.pitch` plus `shard.tilt` times the lift, Y to `shard.yaw` and Z to zero.

### Gem cutting

Apply `polish` to opal, garnet and sapphire cutting. The pin vise has its base group at `vise.origin` with YXZ rotation X equal to `vise.pitch` and Y equal to `vise.yaw`. Turn its child about local Y by `vise.twist`. Start at full twist, ease to zero between the first two `vise.phases`, then ease back to the initial twist between the final two phases. The chisel touches the table at 0.625 and runs across it to 0.75. `points` are local coordinates in the moving vise. `vise.tableHeight` and `vise.tableRadius` describe the broad, flat crown.

## Rig verification

Both assembled GLBs are checked against the catalog hashes before measuring. The audit samples 257 phases per skill and includes the supporting wrist, working edge, both boot anchors and the projected width of the bareheaded starter hero with tools. Each log reports `frame.min` and `frame.max` as horizontal distances in meters relative to the available screen center at the tested yaw and offset, excluding scenery. These measurements are independent of the chosen HUD side.

| Pose | Yaw | Horizontal offset | Pose samples |
| --- | ---: | ---: | ---: |
| Scavenge | 0.58 | −0.18 | 129 |
| Clean | 0.61 | −0.13 | 129 |
| Polish | 0.83 | −0.17 | 97 |

The cloth keys are sampled less densely. The bake leaves all body, costume, equipment and combat actions intact.
