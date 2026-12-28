# Crosswind

The Wayfarer pulls one edge of a broad silk cowl over the sword shoulder
and fastens it with an acorn. On the other side the rolled pleat tucks
under the raised edge of the collar. The scarf tails fold around the
cloak. Two leather lames follow the existing sword arm, with a raised
brass hem and a beaten oak sprig. The underlying armor and dye slots
remain independent.

## Rebuild the editable source

Use a separate checkout of the **12.33.8** armory and game catalogs,
with the new Crosswind scripts present. The cut depends on the preceding
Lantern Vow and boot fitting. Run from the repository root with Python
3.13, bpy 5.1.2, NumPy, the `zstd` CLI and Python `zstandard` 0.25.0.

```sh
python art/armory/crosswind/build.py build/crosswind --step 1 --reference
```

The bake writes a portable `native/Oathbound-Armory.blend`, two rebuilt
catalogs and their manifest in `assets/sculpture`, and JSON measurements
in `review`, all beneath `build/crosswind`. Keep the cleaned native file.
The unassembled GLBs in `raw` contain three slots each and cannot be used
as stand-alone characters. Use `--resume` to export the same cleaned bake
again, or run the `_session contacts` command below for motion checks only.

The assembler accepts only the Wayfarer's `neck`, `cloak` and `shoulders.R`.
It verifies all 45 other slot records, 213 joints, bind matrices, 21 clips,
images and shared dictionary ranges in each tier. When combining this
change with other artwork, install the native master and the two compiled
catalogs, then take only `hero` and `heroCombat` from the generated manifest.
Preserve the other installed entries. Rebuild the standalone game.

## Review motion and contact

Run the native shell test on an installed armory with the following command.

```sh
python art/armory/crosswind/build.py _session contacts art/armory/native/Oathbound-Armory.blend build/crosswind/review/installed
```

The native review includes the head, two scarf ends, sleeve and outer
shoulder shells. It reports triangle contacts per action and the greatest
distance from the clasp and knot samples to the cowl. A scarf sewn into
the cloak shares a short section with its backing. Check the furthest
contact row as well as the number of frames.

The optional second test reconstructs both reduced catalogs from their
actual compressed bytes. It applies the same sampled native motion to the
shipping vertices, using the reduced weights for every material on the
neck and left shoulder. Run it on the separate candidate as follows.

```sh
python art/armory/crosswind/packed_contacts.py --assets build/crosswind/assets/sculpture --armory build/crosswind/native/Oathbound-Armory.blend --output build/crosswind/review/packed.json
```

Omit the two path overrides to review the installed game. Both tests
include additional labor clips when present. The decoded test also covers
the lower lame, edge binding and decorative surfaces. Check any remaining
contacts in the actual workshop views, particularly the overhead axe and
crossed-arm rune poses. A contact count alone does not measure visible
clipping. The native controls and the reduced geometry have different
topology, and neither test represents interpolated poses between samples.

## Fitting observations

Before the final small return fold, the native fitting review covered 1,279 sampled frames in 30 actions,
including the thrust, coppice split and inscription. On those frames
the earlier garment touched the left crown in 77 frames and the chin in
17. The revised pleat cleared both on every sampled frame. The largest
sampled clasp and knot separations were 2.17 and 6.24 mm. The additional
tuck introduced no new intersections between nonadjacent cowl faces in
the rest pose. Some folds still meet inside the collar.

These observations concern the native cowl against the left shoulder
crown and chin. The right sleeve and layered lames can overlap when the
sword arm turns. The two scarf strips also meet near their attachment.
Check the packed geometry independently after every reduction.

Before the final fold, the broader packed test found contacts in 89
inspection frames and 88 combat frames. The crossed arms of Iron Vigil
accounted for 65 in each tier. All included the underlying sleeve. Leather
also met the scarf in 57 inspection and 58 combat frames, mostly during
the same inscription. These counts refer to intersecting triangles across
the entire left slot, including cloth under the armor.

The return fold rolls the inner edge up and towards the chest. Its
root mean square displacement across the mantle is 4.48 mm and its
greatest local displacement is 14.73 mm. In the rebuilt source, no
sampled frames touched the left crown or chin. The broader packed test
found 75 frames in each tier with contact, including 6 on bow draw and
4 on staff cast. The highest overlaps for those two motions were on the
soft undersleeve. No glaive or greatsword contacts remained. The peak
inscription frames included both the sleeve and leather trim. Those
65 frames of contact reflect the original workshop action. Retest
if that action changes.

## Apply the portrait after the garment

Winter Crest takes the fitted cowl and the original Vigil portrait as
inputs. Install the cleaned Crosswind master, both complete hero
catalogs and their manifest entries in the separate checkout. Rebuild
`index.html` with those catalogs for the comparison. Keep the other
pre-existing artwork in that checkout unchanged between steps.

```sh
python art/armory/portrait/build.py build/portrait
PORTRAIT_FIELD=1 node tests/portrait-review.cjs build/portrait
```

The portrait bake edits only the base head and hair. It leaves 46 other
slot records intact in each catalog. The eyes keep their radial maps,
with shallower relief and pigment along the limbal ring. The six stations
in each swept lock use millimetres in the native mesh space. The lower
arc of the raised crest seats against the silver lock. Check this area
in the left, blonde and front images. Also check the two tiny catchlights,
ear reveal, jaw and scarf in the combat camera.

The paired review checks the installed catalog hashes and replaces the
two embedded catalogs in memory for the comparison. It writes the phone
and dressing room views under `test-results/portrait`. The candidate
directory supplies `native/Oathbound-Armory.blend` and the two complete
catalogs in `assets/sculpture`. Install just those and the two new hero
manifest entries, then rebuild the game. Save the original reference
checkout for future comparisons. Reapplying either sculpt to an already
edited master will invalidate the controls.
