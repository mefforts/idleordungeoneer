# Sepulchral Bestiary — original creature sculpts

Six existing creatures from the Sovereign's Crypt, built as original, editable
Blender native geometry. The project keeps its dark, stylized fantasy identity
with a deliberate range from the severe Shade to the curious Shroudling and
Grave Moth. No creature's combat radius, statistics, spawn distribution, drop
rules or collision logic is changed by this catalog.

Open `native/Sepulchral-Bestiary.blend`. Every species has its own collection,
armature, individually named sculpt components, painted pigment, packed
material images and three separate actions: idle, travel and attack. The
master is arranged as a six-specimen gallery; the action tracks are muted by
default so each can be inspected and edited in its native rest pose.

- **Shade:** thick open hood, tapered carved funerary mask with genuine
  apertures, separate recessed eyes, articulated bony fingers, trailing
  layered cloth panels with irregular tears, metal cuffs and clasp.
- **Bone Thrall:** actual open rib cage, independent vertebrae and clavicles,
  sculpted skull and orbital/nasal cavities, separate lower jaw and dental
  arches, distinct long bones, metacarpals and phalanges, weighted burial wrap.
- **Grave Moth:** four individually shaped wing membranes, actual margins and
  small tears, vein geometry, painted wing eyespots, feathery antennae,
  compound eyes, separate thorax and abdomen, six jointed limbs.
- **Bone Scarab:** distinct thick divided elytra with true central gap,
  contiguous segmented abdomen, fitted skull-like head plates and toothed
  independently articulated mandibles, six segmented legs.
- **Shroudling:** compact irregular cowl and rounded mask with two large
  real apertures, warm luminous pupils, hanging weighted cloth and small hands.
- **Grave Crawler:** low six-limbed skeletal predator, separate jointed leg
  bones, open curved rib cage, spinal process sequence, segmented tail,
  independent neck and jaw with sculpted fangs and crest.

The material source paintings are original reference art in `reference/`.
The native authoring textures in `materials/` are regenerated with:

```sh
python3 art/crypt-bestiary/code/make_materials.py art/crypt-bestiary/reference/sepulchral-bestiary-grain.png art/crypt-bestiary/materials
blender -b -t 8 -P art/crypt-bestiary/code/export_bestiary.py -- /tmp/bestiary
python3 scripts/pack-sculpture.py --add cryptCreatures /tmp/bestiary/cryptCreatures.glb
python3 scripts/compact-sculpture.py cryptCreatures
python3 scripts/pack-sculpture-streams.py cryptCreatures
npm run build
```

The Blender export also renders actual native front, game-angle and attack
poses for review. The visible runtime model has separate near and far skinned
cores with one shared face mesh group per creature. Mobile runtime budgets
are verified on the actual standalone file. The native master retains the
full modeling resolution and original material networks.
