# Embervault Ironworks

Original editable scenery for the twelve existing Foundry landmarks and six small visual-only fragments. The **native/Embervault-Native.blend** master contains the separate modeled parts, original packed painted materials, UVs and studio review setup. The references are original art-direction illustrations and surface-grain sheets, not screenshots. The game uses separately exported 3D geometry, not the concept illustration as a backdrop.

The firebox has masonry thickness, actual openings, glowing interior layers and a grate. The hoods are shaped overlapping shells, the chimneys have hollow lips, the coal cart has an open basin and spoked wheels, the crucible has a fitted bellows assembly, the handwheels and chain links are modeled at the part level, and volcanic surfaces have irregular fractured profiles. The source deliberately retains individual components for editing; the game combines them by material and uses a reduced distant tier. Tiny ground patches are instanced, not collidable.

## Reproduction
From the repository root, using Blender 4.x, Python with Pillow and NumPy:

```sh
python3 art/embervault/make_surfaces.py art/embervault/reference/embervault-surface-source.png /tmp/embervault-maps art/embervault/reference/embervault-grain-source.png
blender -b -P art/embervault/embervault.py -- /tmp/embervault-maps/materials /tmp/Embervault-Native.blend /tmp/embervault.glb
python3 scripts/pack-sculpture.py --add foundry /tmp/embervault.glb
```

To export a revised saved native master without re-creating its individual objects:

```sh
blender -b art/embervault/native/Embervault-Native.blend -P art/embervault/export_foundry.py -- /tmp/embervault.glb
```

Copy the eight `foundry-*.jpg` floor/normal files from the generated maps folder into `assets/sculpture/`, then run `npm run build` and `node tests/3d-sculpture.cjs`. The physical floor maps are separate from the landmark material images in the GLB. Original fixture dimensions, footprint collisions and encounter mechanics are unchanged. The master is a mobile-oriented stylized asset pass, not a claim of final production quality.

## Ember and Iron relief finish

The native architecture now contains the original cast ashbird and wing relief, carved anvil tablet, tapered cart ribs, and sculpted flame memorial. forge_relief_finish.py operates on the earlier native architecture source; review_architecture.py generates consistent before and after views. See review-reliefs/ for the exact native review. The normal runtime compositor updates only foundry_arch, foundry_wall, coal_cart and ember_monolith.
