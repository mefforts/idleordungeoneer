# Warding Stations

The swallow shuttle and star graver are fitted to the original 213-bone Iron Vigil armature. The new Blender library contains both tools and actions. Their core animation and tool format is shared with Timber Stations. The tools use vertex pigments, two material groups and no texture loads.

## Bake and check

Run from the repository root with Blender 5, Python with zstd and the installed Node dependencies. The native master and labor scenes are inputs. The bake and inspection scripts never save to those files.

```sh
mkdir -p build/warding/raw build/warding
blender -b art/armory/labor/Iron-Vigil.blend --python-exit-code 1 -P art/armory/warding/warding_bake.py -- build/warding/raw
python scripts/portable-gallery.py build/warding/raw/Warding-Stations.blend build/warding/Warding-Stations.blend
blender -b art/armory/native/Oathbound-Armory.blend --python-exit-code 1 -P art/armory/warding/warding_review.py -- build/warding
WARDING_CATALOG=build/warding/raw/warding-catalog.js node art/armory/warding/warding_check.cjs heroCombat
WARDING_CATALOG=build/warding/raw/warding-catalog.js node art/armory/warding/warding_check.cjs hero
```

The review links the cleaned actions and tools to the modular hero. The simple beater and blank are temporary registration guides. The game supplies the full workpieces. Set `WARDING_VIEWS=ward-throw,ward-beat,rune-touch,rune-tip` for a small set of posed inspections. The full gallery also includes close views of the grip, the point of contact and each tool in isolation.

## Working coordinates

Use `D3_WARDING_CATALOG[kind].contact` for the receiving surface, relative to the unscaled Y-up hero root. Rotate and scale all parts together. `referenceFrame` is the one-indexed Blender frame. `referencePhase` is the normalized equivalent during playback. The motion never grants rewards.

- In **ward**, the right hand passes an open maple shuttle with a wrapped silk bobbin through the shed. Its grip travels from `shuttle.fromPoint` to `shuttle.toPoint` and back, with cubic smoothstep easing on each leg. The eye is `shuttle.tip` toward positive X from the grip. The tool lifts during the second half. The left hand pulls the beater in and returns it on its own `beater.phases`. Its grip moves along Z while the bar stays parallel to X.
- In **rune**, the disk's upper surface is centered on `frame.origin` and slants toward negative X. Center the leather grip of the brass bail at `grip` along `gripAxis`. Its two posts land on the rim outside the fist. The four edges of the cut follow `points`. Each point is also given in local `pointsUV` coordinates. Interpolate neighboring points by cubic smoothstep over their `phases`. The graver makes contact at 0.1875, reaches the far tip at 0.5 and closes the cut at 0.8125. It clears the surface during the return.

## Fitting the graver

The support hand circles the rim by 50 degrees. The blue grip is 228 mm from the center along the plate and sits 8 mm below the work plane. The blade turns about the normal through its tip, keeping its inclination to the plate while the two elbows drop to either side. The left fingers close on a shaft of radius 11.7 mm. The right holds the thicker graver wrapping, roughly 15.4 mm in radius. Both hands inherit their original bones and joint lengths. The loom uses its original grip.

To compare against the previous straight tab, use the original catalog and workpiece script from the same earlier revision. Keep them under `build/reference`. Use an `index.html` built with the armory to inspect. The comparison verifies the unchanged loom and graver geometry, the stroke coordinates, the other animation channels, and the world positions of the graver tip, support and planted feet.

```sh
node tests/graver-pose.cjs build/warding/raw/warding-catalog.js build/reference/warding-catalog.js src/labor-warding.js build/reference/labor-warding.js
```

The results under `test-results/graver` include the 390 × 844 stage, a reverse view and a close inspection of both hands. Check that the support is clear of the rim and that the cutting arm stays below its shoulder.

## Cost and tolerances

The same runtime decoder and skeleton are used in the tests. Each run checks the hash of the restored GLB, then samples every 1/256 of the cycle. This includes the interpolated samples between the authored half-frame keys. A missed tool target over 1.5 mm, misplaced supporting grip over 2 mm, or foot drift over 1 mm fails the check. The animation uses fewer keys on the loose cloth. The optional `WARDING_PROFILE=1` flag measures CPU time for the mixer and world-matrix update only. It excludes rendering and GPU work.

| Tool | Triangles | Material groups | Geometry buffers | Clip arrays |
| --- | ---: | ---: | ---: | ---: |
| Swallow shuttle | 2,276 | 2 | 57,144 bytes | 66,620 bytes |
| Star graver | 1,236 | 2 | 34,488 bytes | 66,620 bytes |

The catalog is 131,873 bytes. Both decoded actions use 175 tracks. Geometry and clip costs in the table cover typed array storage only.

The fitted rune action covers 129 native poses. Its tightest elbow angle is 44.18 degrees, and wrist bend peaks at 9.42 degrees or less. At 257 playback samples per tier, the maximum tip error was 0.247 mm, the support error was 0.075 mm and boot drift was 0.103 mm or less. In both tiers the supporting hand kept more than 15 mm of clearance from the disk and 16 mm from the start of the end fittings. Some contact is visible where the fingers press into the leather. The closest palm sample on the compact graver hand lies 3.1 mm inside the nominal wrap radius. These checks describe the sampled poses and the specific fitted armory.
