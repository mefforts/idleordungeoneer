# Painted skilling backgrounds

Each 1536×1024 source atlas contains four equal 768×512 scenes, read left to right, top to bottom.

| Atlas | Top left | Top right | Bottom left | Bottom right |
| --- | --- | --- | --- | --- |
| outdoor | Oak woodland | Iron mine | Smithing forge | Overgrown ruins |
| workshops | Fletcher | Weaver | Rune engraver | Jeweler |
| advanced | Coal mine | Willow grove | Ancient dig | Garnet cave |

Keep the lower foreground clear for the animated character and its work prop. Arrows need continuous wooden shafts, small triangular heads and feather tails; bows need visible strings joining their tips. Tools have separate recognizable heads and handles. Loom threads, furniture and architectural supports should form coherent structures. These backgrounds contain no characters or hands; the shared avatar rig supplies them.

Run `npm run art:skilling-backgrounds` to encode the metadata-free WebP atlases, then `npm run build` to embed them in the standalone game. The build retains the existing scene and tier mappings. `npm run review:skilling-art` captures actual rendered scenes, mobile views and weaving grips.

The v11.6.2 backgrounds remain available in Git history.

## Detailed workshop stages

The 3D scenes use original, separately painted WebP sheets. These files are build inputs and are independent of the four-panel classic backgrounds.

- `iron-vigil.webp` and `lantern-loft.webp` each contain two stacked panoramas. Mining and forging share the first sheet. The outdoor chopping block and indoor fletcher's bench share the second.
- `workpiece.webp` supplies the mineral, iron and wood surfaces on the ore and anvil. `windfall.webp` contains bark and end grain across the top, polished walnut and split heartwood below. The bark wraps around each half of the billet. Its end grain and fresh inner face stay attached as the axe opens the split.
- The complete characters, handheld tools, cutting block, log, nearby trestles, arrow cradle and rack are rendered in the shared WebGL scene. Pose and equipment changes require no edits to the panoramas.
- `ward-ateliers.webp` contains the weaver’s loft and the graver’s sanctuary. The upper row of `moon-moth.webp` supplies two embroidered patterns. The bottom pair supplies slate and worked brass. The loom has a flexible textile grid and alternating warp threads. The graver cuts into a tilted disk, with the four sides of its luminous inlay extended from the same hand guides that drive the tool.
