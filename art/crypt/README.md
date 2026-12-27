# Blackglass — Sepulchral Court

This is the game's original Crypt landmark library, not a separately rendered fixed level. All twelve existing scenery categories retain their existing simulation position, collision and scaled visual bounds. The native gallery includes the original Rime module used in the Rift, plus six small decorative relics and their actual mesh components.

- `native/Blackglass-Architecture.blend`: editable master gallery, packed source maps and named component meshes.
- `reference/crypt-surface-source.png`: original painted four-quadrant source atlas for slate, worn stone, rubble and bronze. The actual runtime maps use periodic boundary corrections rather than mirror repetition.
- `make_surfaces.py`: creates the runtime material and matching tangent-space normal maps from that source.
- `refine_landmarks.py` and `ornaments.py`: restored original six architecture modules from the project's prior cathedral master, with molded arrises, carved lancets and fitted memorial relief.
- `skull_sculpt.py`: connected cranial bone geometry, carved sockets/nasal aperture, fitted teeth and mandible, individually shaped long bones and wax drips.
- `relics.py`: builds the remaining landmark categories, derives tree geometry and the memorial effigy from the project's own Overgrowth/Oathbound source masters, composes ground detail, saves the native gallery, and exports actual near/far GLB meshes.
- Native review images are sculpt renders, not the mobile game's actual screenshots. Browser review files are produced by the release validation suite.

The existing Crypt floor shapes are visual only. Four world-locked material weights sum to one, with depth-specific paving, relief and side-aisle debris. No faux ground symbols represent active attacks. Up to three nearby actual fixture lights are enabled in the detailed view, scaled with the renderer's quality setting. Ground cover is low, nonblocking, instanced and deterministic across scrolling viewports.

Re-export from the retained native gallery with `blender -b native/Blackglass-Architecture.blend -P export_gallery.py -- LANDMARKS.glb`, or recreate the gallery from the prior original cathedral master and the two existing native masters under `art/overgrowth/native` and `art/armory/native`. Use `python scripts/pack-sculpture.py --add landmarks LANDMARKS.glb`, followed by `npm run build`. All runtime art remains embedded. The original geometry and maps are preserved in the native master, with gameplay LODs reduced only at export.

The new art does not establish measured frame rate on a physical phone, and it is not yet a finished AAA-quality game. The asset and terrain checks plus actual browser validation measure render paths and geometry, not a real phone's GPU performance.

## The last vigil

The brazier and mausoleum share a closed-eyed guardian mask and a
funerary moth. A loop of ten links carries the lost point of the crown
between the swords in the lock. Both swords and the rear memorial
survive in the distant version. The two blue surfaces of the brazier
carry the glTF material flag `vigilFire`. The bronze, stone and amber
candles stay rigid. The game locates each light from the emissive meshes.

To regenerate the pair, run these commands from the repository root
with Blender 5.1. Save to a second master so the gallery stays intact.
The script checks both bounds against the loaded native models and
the selective packer compares the seventeen other landmarks byte for
byte. The test restores the runtime catalog, checks both detail levels
and casts rays at the light sources from the authored approach angles.

```sh
blender -b art/crypt/native/Blackglass-Architecture.blend -P art/crypt/the_last_vigil.py -- /tmp/vigil.blend /tmp/vigil.glb
python3 scripts/merge-static-sculpture.py landmarks /tmp/vigil.glb brazier mausoleum
python3 scripts/pack-sculpture-streams.py landmarks
node tests/requiem.cjs
```

The mausoleum uses the gallery's existing `stone_hi` albedo, normal
and roughness maps. The grain turns around each cut face. Pigment varies
across the lower courses and the sheltered rear of the building. To
refresh the stone alone, pass just `mausoleum` to the selective packer
after exporting the two modules. That keeps the existing brazier bytes.
