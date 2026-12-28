# Reading a fight on a phone

The same five enemies approach the Wayfarer at the gate. The opening mushroom is taking damage. Look at the label as the camera follows the hero away from the path. It used to stay behind when the target moved.

[Earlier recording](https://github.com/mefforts/idleordungeoneer/raw/refs/heads/speckled-wood-views-1-replay/art/review-mobile/speckled-wood/replay/gate.mp4) · [Revised recording](https://github.com/mefforts/idleordungeoneer/raw/refs/heads/second-approach-views-1-replay/art/review-mobile/second-approach/replay/gate.mp4)

| First cut | As the pack closes | Turning back |
| --- | --- | --- |
| ![Sword over the mushroom](frame-008.jpg) | ![Tracking the first target](frame-078.jpg) | ![Pursuers in shadow](frame-210.jpg) |

These are eight-second motion studies recorded in Chromium with a 390 × 844 viewport. Each movie contains 240 browser frames at 30 fps, with Auto driving the actual combat loop at half speed. The camera starts in the same place with the same seeded actors. Each movie covers four seconds on the game clock. Neither measures frame rate on a physical phone.

The revised recording includes Rowan Way, the moving sword, split light and target-relative damage labels. It precedes the final leather fitting, the dense-burst optimization and the following approach correction. Numbers can still cross a second creature in a tight pack.

## When to press

A distant companion used to switch on braking at 17 units. A 13-radius pursuer directly above the hero needs to get closer than 15.45 units to hit on the projected floor. The first enemy slowed to a standstill while the shield kept predicting a hit.

- Run `node tests/pack-approach.cjs` to check first contact in 32 directions, with six body sizes and two time steps. The test also checks collision spacing and reversed update order.
- Run `node tests/grounded-melee.cjs` to play the encounter through the combat clock in both views. Keep the hero still. With a second pursuer 1,500 units away, the shot at a parry and the first hit must still happen on the same ticks as the solo fight. Repeat with a deliberate guard and confirm that it catches the hit.

Nearby creatures still push each other apart. Motion away from the threat can also take the hero out of reach.
