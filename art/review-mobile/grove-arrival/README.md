# Arriving in the Grove

The paired frames hold the hero at the starting location, with default equipment and one mossling. Each pair uses the same integrated development build, including the new Grove architecture, painted terrain, lighting and HUD. The five first-band site placements are the only difference between frames within a pair.

On the 390 × 844 view the center of the hanging light moved from 12.4% across and 0.6% down to 51.5% across and 11.9% down. On the 320 × 640 view it moved from above the frame to 8.8% down. The oak crowns frame opposite corners and the opening lane remains clear.

The 320 × 640 frame uses the lowest quality setting. The 390 × 844 and 430 × 932 frames use high quality. The 1100 × 710 frame uses medium quality. All four were captured in Chromium with a touch viewport. Each JSON reports the actual projected positions, game location, renderer calls and quality.

Run `node tests/grove-arrival.cjs` after building to record the revised layout. Set `ARRIVAL_HTML` to an earlier standalone build and `ARRIVAL_VARIANT=before` to capture an earlier layout. Check movement and collisions with `node tests/environment-composition.cjs` and `node tests/ground-site-frames.cjs`.
