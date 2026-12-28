# Rowan Way

The same five creatures, starting gear, camera and lighting in the WebGL game. The ground has four new pairs of color and relief maps. The fine ink edge softens close to the ground. The court checks the depth of the oak’s boughs against the characters behind them.

| Place | The Knight’s Wake | Rowan Way |
| --- | --- | --- |
| Gate | ![Old gate](before-gate.jpg) | ![Gate](after-gate.jpg) |
| Empty path | ![Old clearing](before-clearing.jpg) | ![Clearing](after-clearing.jpg) |
| Court | ![Capling behind a bough](before-court.jpg) | ![Cap visible](after-court.jpg) |
| Beyond the road | ![Old ground cover](before-edge.jpg) | ![New ground cover](after-edge.jpg) |
| Ruins | ![Old floor](before-ruins.jpg) | ![Broken stone](after-ruins.jpg) |
| Short phone | ![Old small](before-small.jpg) | ![New small](after-small.jpg) |

## Landscape

![Earlier wide view](before-wide.jpg)

![Rowan Way wide view](after-wide.jpg)

These are synthetic encounters in a mobile browser viewport. The short phone uses the lowest graphics budget and culls some of the party. Camera framing and collision footprints stay the same. Foliage can still briefly cross an actor at a thin branch tip.

Rebuild the four pairs with `node art/terrain/pack-depths.cjs assets/sculpture grove` and then `npm run build`. Run `node tests/rowan-way.cjs` with an optional earlier standalone file as the last argument. The [oak visibility check](../../../tests/oak-sightlines.cjs) walks both trees with their in-game geometry.
