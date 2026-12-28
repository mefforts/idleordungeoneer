# Glade Watch

These are Chromium captures of staged encounters in the actual renderer, with deterministic actors and camera positions. The field study tests the lighting and control cues. The workshop study compares the two fitted hand slots against the Star Graver version. Each study isolates its own changes before the combined build.

| In the field | What to check |
| --- | --- |
| [Guard timing](guard.jpg) and [classic view](classic.jpg) | The shield points to the body the player can parry at a standstill. |
| [Forest gate](gate.jpg) and [court](court.jpg) | Look for the split light over the floor and the silhouette under the canopy. |
| [Edge of the room](edge.jpg) and [landscape](wide.jpg) | The ground stays aligned to the light when the camera travels. |

The moving-camera checks in `tests/atmospheric-volumes.cjs` and the crossing-attack checks in `tests/auto-work-hud.cjs` exercise behavior that the stills cannot show. The latter also runs a mining and forging order at 320, 390 and 844 pixels wide.

| Arm study | Before | Fitted |
| --- | --- | --- |
| phone-41 | [Source](source-phone-41.jpg) | [Guard](elbow-phone-41.jpg) |
| front-41 | [Source](source-front-41.jpg) | [Guard](elbow-front-41.jpg) |
| reverse-41 | [Source](source-reverse-41.jpg) | [Guard](elbow-reverse-41.jpg) |
| right-41 | [Source](source-right-41.jpg) | [Guard](elbow-right-41.jpg) |
| left-41 | [Source](source-left-41.jpg) | [Guard](elbow-left-41.jpg) |
| hd-guard | [Source](source-hd-guard.jpg) | [Guard](elbow-hd-guard.jpg) |
| hd-mine | [Source](source-hd-mine.jpg) | [Guard](elbow-hd-mine.jpg) |

The guard follows the hinge, with bindings built into the compact mesh. The blue undersleeve still makes an uneven line at the lip in the closest view. The lower edge of the shoulder plate and its gilt twig also need work at this distance. See [fit and measurements](../../armory/elbow/).
