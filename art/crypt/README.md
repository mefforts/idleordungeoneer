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
