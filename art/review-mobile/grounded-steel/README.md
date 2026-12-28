# Grounded Steel

## When the sword should stay up

The target is outside a sword’s reach along the ground. The older upright test let the hero attack the head from too far away. The new test uses the floor projection between the two actors. This changes melee range and ordinary contact. Projectiles and area attacks still use their existing volumes.

| Camera | Earlier reach | Corrected reach |
| --- | --- | --- |
| 3D | ![Early attack](beyond-before.jpg) | ![Out of reach](beyond-after.jpg) |
| Classic | ![Early attack in Classic](classic-before.jpg) | ![Holding position in Classic](classic-after.jpg) |

## When the blade should connect

These pairs isolate a walking thrust with and without the weight shift. Both sets use the revised range. The hips move into the cut while each boot keeps its animated pose. At a steep upward angle the hero can still hide part of the target.

| Strike | Original stride | Revised stride |
| --- | --- | --- |
| Down the screen | ![Earlier](before-lower-impact.jpg) | ![Forward weight](after-lower-impact.jpg) |
| Diagonal | ![Earlier](before-angled-impact.jpg) | ![Diagonal cut](after-angled-impact.jpg) |
| Side, windup | ![Earlier](before-side-wind.jpg) | ![Approach](after-side-wind.jpg) |
| Side, contact | ![Earlier](before-side-impact.jpg) | ![Strike](after-side-impact.jpg) |
| Side, recovery | ![Earlier](before-side-release.jpg) | ![Return](after-side-release.jpg) |
| Up the screen | ![Earlier](before-upper-impact.jpg) | ![Upper angle](after-upper-impact.jpg) |

The studies use the earlier Overgrowth ground art and a fixed 320 × 568 browser camera. The motion study uses the fitted cowl. Test scenes use synthetic saves and hold the selected instant for inspection.

## Checks

- Run `node tests/grounded-melee.cjs` for 32 headings across both views and 512 approaches across steady and irregular simulation steps.
- Run `MELEE_SURFACES=1 MELEE_GAITS=1 node tests/sword-native-contact.cjs` to inspect the blade against six creature forms and eight headings. Walking samples cover eight stride phases at three distances inside maximum reach.
- The first walking version connected on 1,045 of 1,152 samples. In the revised motion all 1,152 connected, including the 384 just a quarter of a world unit inside reach. The contact check covers the sampled poses. It does not establish a hit at every possible orientation or for every creature in the game.
