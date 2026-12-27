# First Embers

The same Magma Heart warning at 390 × 844, followed by the first handoff between islands. Compare the player's face, sword and the molten heart. The earlier icons drew over the characters. The new floor stays below them. The thin inner arc shows the limit for the center of the player's feet and the time left to move.

| Earlier cast | Current cast | First crossing |
| --- | --- | --- |
| ![Previous warning](../clear-passage/islands-after.jpg) | ![New Magma Heart warning](warning.jpg) | ![First and second diamonds illuminated together](crossing.jpg) |

[The same crossing in the classic view](classic.jpg) uses the same stone positions. The arena comes from the actual boss encounter. These frames use a scripted camera and cast time in Chromium.

| Woodcutting to Iron | Warding to Iron |
| --- | --- |
| ![Ranged recipe and proposed switch](wood.jpg) | ![Magic recipe and proposed switch](ward.jpg) |

The order tests use 320 × 568, one occupied job slot and a tracked second weapon refinement. The player can review the proposed switch before accepting. With another free slot, the existing gatherer stays at work.

Run `node tests/quenching-floor.cjs --all` and `node tests/iron-order-ui.cjs` after building. The floor test checks the damage boundary on both sides of every open stone, the changing overlap, web and classic render paths and release at the end of the cast.
