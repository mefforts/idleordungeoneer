# Close Quarters

These Chromium captures use a 320 × 568 CSS-pixel viewport, a stock sword and scripted controls. The opening uses seed 137. The shield points toward the next attacker. Its center turns teal when a parry can catch the hit.

| Moment | Earlier layout | Current layout |
| --- | --- | --- |
| First attack, 0.87 s | ![First creature among the controls](solo-before.jpg) | ![First creature in the open lane](solo.jpg) |
| Three attackers, 25.17 s | ![Timing cue under the meter](trio-before.jpg) | ![Timing cue between life and weapon](trio.jpg) |

The first comparison isolates the short-screen layout. The second uses that layout on both sides and compares the marker placement and turning change. Both replays have the same 28 health and nine kills at that instant. Timing and collision stay in the combat simulation.

| Left hand with a boss cast | Right hand with a sword objective |
| --- | --- |
| ![Classic left-handed layout](left.jpg) | ![Classic right-handed layout](right.jpg) |

Run `node tests/field-aperture.cjs` for touch and cue checks. Run `node tests/hero-grounded-gait.cjs` with WebGL for the turn and ankle measurements. The test samples the grounded foot during the same 45-degree correction and verifies 30 and 60 Hz direction changes. A pivot still moves the ankle.
