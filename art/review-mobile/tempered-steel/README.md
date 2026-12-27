# Tempered Steel

These are full frames from the game in Chromium with a 390 × 844 CSS pixel viewport, simulated touch and a fresh game state. They show controlled creature placements. Browser emulation doesn't measure phone performance.

## Across the four regions

[Overgrowth](grove.jpg) · [Embervault](embervault.jpg) · [Hollow Crypt](crypt.jpg) · [Astral Rift](rift.jpg)

The Overgrowth frame follows the opening exchange in Auto. The other rooms are paused to hold the poses for comparison. The lighting test uses the actual combat rig for the small portrait. It compares the decoded pixels for two outfits in neutral light and all four regions.

## South of the furnace

| Pose | Original floor | With castings |
| --- | --- | --- |
| Walking south | [Before](approach-before.jpg) | [After](approach-after.jpg) |
| Six creatures | [Before](iron-before.jpg) | [After](iron-after.jpg) |

Both sides use the same lighting. Each pair switches a single mesh while the camera and simulation hold still. The line adds 4,387 triangles and one draw when visible. It reuses an existing surface texture. Its five castings cool from liquid amber to a broken blackened shell. The space between the two racks stays clear.

Run `node tests/casting-line.cjs --all` after building to walk the route and compare attack warnings at 320, 390 and 430 CSS pixels. The test checks actor positions, stage placement, projected warning masks and the change in draw calls. Run `node tests/field-portrait-light.cjs` to compare the two face captures across rooms.
