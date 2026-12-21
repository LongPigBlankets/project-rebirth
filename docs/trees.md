# Trees

The valley grows seven species: oak, maple, birch, elm, poplar, spruce and fir. Every
wood resource is one tree. `scripts/tree_library.gd` grows the meshes by rule;
`scripts/tree_factory.gd` picks a species for each site and places it.
`world_view.gd` asks the factory for each wood resource; picking and shadow settings go
through the same factory. The library also draws the valley's bushes (see
[Bushes](#bushes)).

## Species

| Species | Height (m) | Crown | Bark | Where it grows |
|---|---|---|---|---|
| Oak | 10–14 | broad dome on three leaders | grey-brown, deep cracks between tall plates, lichen | meadow, woods |
| Maple | 10–13 | oval on two leaders | grey, shallow fissures between long plates | meadow, woods |
| Birch | 11–15 | narrow, twigs weeping | white with lenticels and dark marks, black fissured foot | water's edge, uplands, woods |
| Elm | 12–16 | vase on three leaders | brown, deep corky ridges | meadow, water's edge, woods |
| Poplar | 15–20 | tall column | grey-green with dark diamonds, furrowed foot | water's edge |
| Spruce | 13–18 | spire, branches sweeping down, tips up | small reddish scales | uplands, woods |
| Fir | 12–16 | bushy cone, wide at its foot, on a bare trunk for the lowest quarter | smooth grey, resin blisters | uplands, woods |

The [outer woodland](expanded-world.md) also grows pine. Its 14–19 m trunk carries a loose crown of ascending branches above a long bare lower section. It uses the fir needle sprays. The seven original species keep their settlement seed assignments.

A tree **grown in the open** (fewer than two other trees within 5 m) spreads its crown to
its species' full width. One **grown in a stand** is 10% taller, with a crown 60% as wide
starting higher up. Each species has three variants. A tree's id picks its variant,
turn and size (0.88–1.14×).

**Sites** (`TreeFactory.site`):

- **By water**, within 9 m of a water tile: poplar, birch and elm, with some maple and
  oak.
- **Uplands**, ground 2.5 m or higher: spruce, fir and birch, with some oak.
- **Woods** (a stand): oak and maple, then elm, birch, spruce and fir.
- **Open meadow**: oak and maple, then elm, birch and a few poplars.

One species leads each patch of about 12 m (its weight ×4), so woods grow in groves
rather than salt and pepper. The start map has 306 trees: 104 oak, 74 maple, 34 birch,
39 elm, 16 poplar, 23 spruce and 16 fir. 200 of them grow in stands.

## How a tree is grown

`TreeLibrary.plan(species, variant, form)` lays out the structure. `tree(…, level)`
draws it into a mesh with two surfaces, bark and leaves. Both are cached, and all 84
meshes build in under half a second.

1. **Roots and trunk.** Five root flares enter the ground. The trunk is gently sinuous
   and tapers from a flared base. Oak, maple and elm fork into leaders at 36–48% of
   their height.
2. **Scaffold branches.** They leave the trunk or leaders at the species' angle and
   reach toward the crown's outline (`envelope()`: dome, oval, narrow, vase, column or
   cone). Broadleaf scaffolds each carry two secondary branches. Steep limbs stop at
   the crown's top.
3. **Leaves.**
   - *Broadleaves*: 170–240 leaf clusters fill the outline, thickest toward its
     surface. Each is five cards on a short twig from the nearest limb; scaffolds are
     clipped at the crown's surface. A cluster more than 1.8 m from any limb shows no
     twig, because long straight twigs read as wires.
   - *Conifers*: branches in whorls, frond cards all along each, turned every way about
     the branch. The fronds grow with the room at their height: long in the skirt,
     short toward the point. Each branch stops short of the outline by about a frond's
     length, so the fronds, not the branch tips, draw the cone.
     - Fir: 170 branches in whorls of six, eight fronds each, a quarter more (and a
       quarter longer) in the upper crown. Its crown is a straight cone from a quarter
       of its height, the lowest whorls a little shorter so the foot is rounded, not a
       flat skirt.
     - Spruce: 150 branches in whorls of five, seven fronds each, hanging. Its spire
       keeps branches low on the trunk.
     - The leader stops short of the top, under a small upright leading shoot.
   - Near cards fold 22° down their spine, so none is ever seen wholly edge-on.
   - Broadleaf cards face mostly up and out, so they look full from the strategy
     camera; the leaf shader turns them toward a lower viewer (below).

Leaf cards show sprays from the leaf atlas. Their normals lean out from the crown's
surface, so a crown shades as one soft mass. The atlas normal adds each leaf's own tilt.
A card's colour alpha records how far out it sits, and inner cards are shaded.
- A broadleaf crown is taken as its ellipsoid for this.
- A conifer's is its cone (`TreeLibrary._crown_shell`). As an ellipsoid, its skirt
  faced the ground and the middle of its cone counted as deep inside, so the whole tree
  drew nearly black.
- The far level's larger conifer cards keep their tips where the near cards' tips are
  and grow back along the branch. Reaching past the near cards, they had shaded the
  whole sunlit shell, since the far level casts every tree's shadow.
- A flat far card is one quad; a folded near card is two.

### Leaf atlas

`tools/bake_leaves.gd` renders each species' sprays (`scripts/leaf_shapes.gd`) straight
down into `assets/trees/leaf_atlas_color.png` (colour, coverage in alpha) and
`leaf_atlas_normal.png` (normal x and z in red and green, each leaf's own random number
in blue, 0 on twigs; coverage in alpha). There are two sprays per species, in 512 px
tiles.

- **Broadleaf spray**: a stem with 13 side twigs, each with two sub-twigs. They
  carry leaves 5–8 cm long in the game, of the species' outline: oak lobed, maple with
  five lobes, birch toothed and ovate, elm oval and serrated, poplar a rounded delta.
- **Conifer spray**: a frond of 22 side shoots, each with three sub-shoots, dense with
  needles 2.5–4 cm long in the game. Spruce has needles all round; fir's lie flat either
  side. Each shoot is darker toward its base and lighter at its tip, where this year's
  growth is. The twigs are dark and thin, hidden under the needles.
  - Earlier sprays read as ferns: 13 widely spaced shoots of 6 cm needles. Their twigs
    were as light as the needles, and each needle's pale midrib (a highlight line on a
    broad leaf) made it half grey.

About one leaf in twelve shows its paler underside. Leaf colours are linear albedo,
near the meadow grass's; needles are about half as bright as broad leaves, as real
ones are.

The bake needs a display, and draws its own frames (macOS stops drawing a window other
windows cover, and waiting for the display's frames hung the bake). **Re-import
afterwards** (`godot --headless --editor
--import`): the game reads the imported copy, so an un-imported bake has no effect.

```sh
godot --path . --script res://tools/bake_leaves.gd
```

### Shaders

- **`shaders/tree_leaves.gdshader`**:
  - Alpha-scissored cards. Coverage is kept up in the mipmaps, so far crowns stay full.
  - **Broadleaf cards turn toward the viewer.** A card is a flat image of a whole spray
    about a metre long. Cards face mostly up, so from eye level many were seen nearly
    edge-on, as boards with straight edges. Each broadleaf card now turns about its own
    spine toward the camera, by up to 60° (`turn_to_view`), and less as the camera
    looks along the spine.
    - The twig end stays in place, and the leaf normals turn with the card.
    - Each corner's place off the spine is in `CUSTOM1`: across it along the tangent,
      and below it along the face.
    - Conifer fronds keep their shelves: their flat tiers are how firs and spruces look.
    - In the shadow pass the cards turn toward the sun instead, so shadows do not move
      as the camera does.
    - Orbiting a tree, turned crowns change less from frame to frame than flat ones,
      since fewer cards pass edge-on and fade (`orbit-0`…`orbit-7` views).
    - It costs nothing measurable.
  - Crossed cards were tried as the alternative: a twin per card, turned 90° about its
    spine. They removed the boards too, but doubled the leaves drawn. The trees' GPU
    time rose 1.3–1.9×: +2.4 to +3.4 ms from the strategy camera and over the woods. The
    crowns also turned heavy and dark, and conifers became solid black cones.
  - Cards still seen nearly edge-on fade out rather than drawing as dark lines.
  - Near the camera, a dither thins cards out: broadleaf cards between 3 and 1.5 m,
    conifer fronds between 5 and 3 m.
  - Leaves transmit light as albedo squared, scaled up, so a backlit leaf glows
    yellow-green instead of going white under the tone curve. The shader's
    `translucency` is 0.45 (it was 1, which lit crowns from inside), and needles
    transmit a third as much.
  - A waxy sheen shows on upper faces only, and little at a graze, where it would
    frost the crown's top.
  - Inner leaves are shaded and a little warmer. Their shade dims the sun as well as
    the sky (`inner_shade` 0.65), since in a real crown they lie in the outer leaves'
    shadow, finer than the shadow map resolves.
  - Broadleaf greens are a little deeper and less lime than the atlas
    (`broadleaf_tint`), so from above a wood is darker than the meadow round it.
    Conifers keep theirs.
  - Greens vary at three scales, all within the species' own range:
    - each tree, a little yellower or bluer, lighter or darker (broadleaves about
      ±8% in hue and ±11% in brightness; firs and spruces keep a narrower range);
    - each cluster of cards on a broadleaf branch (`TreeLibrary._cluster_shade`):
      some younger and yellower, some older and darker, a few a touch bluer;
    - each leaf, from the atlas.
  - Crowns lean with the gusts, and each card flutters on its own. `motion_time` pins
    the sway for captures.
- **`shaders/tree_bark.gdshader`**: bark is drawn on each limb's own cylinder. The
  pattern count around a limb is a whole number set by its base radius, so it wraps
  without a seam and spreads as the limb tapers.
  - Oak, elm and maple: rounded ridges between meandering vertical fissures, with the
    odd crack across.
  - Birch: white with lenticels and black diamond marks, fissured at the foot.
  - Poplar: grey-green with dark diamonds.
  - Spruce: scales. Fir: smooth grey with resin blisters.
  - Relief comes from the pattern's height through screen-space derivatives. Fine
    detail averages out with distance rather than aliasing.
  - Lichen grows on the broadleaves' older bark and moss at the foot.
  - The trunk's foot swells into five buttresses.

### Shade under the crowns

A crown hides much of the sky from the ground under it. `scripts/canopy_map.gd` keeps a
map of how much sky the crowns leave open over the valley, one texel a metre, and the
ground, grass and stones take it as ambient occlusion (`shaders/canopy.gdshaderinc`).
- Each crown is a disc of its width at the height of its underside (`crown_of`: 30% of
  the way up the crown of a broadleaf, 15% for a conifer), 0.8 dense for a broadleaf
  and 0.9 for a conifer. It hides the disc's view factor times that density.
- Under an oak's trunk about half the sky stays open. The deepest wood keeps 0.12.
- `world_view.gd` stamps the woods' trees at load and takes a felled tree's crown out
  again as the tree goes, rewriting only the texels it touched.
- The trees and their shadows are unchanged; the lighting side is in
  `docs/lighting-looks.md`. Bushes are not in the map.

### Seasons

`TreeLibrary.set_season(autumn, leaf_fall)` sets two uniforms on the shared leaf
material, so every tree, near or far, and its shadow follow at once. Nothing in the
game calls it yet: it is ready for a calendar.

- `autumn` (0 summer to 1): each broadleaf leaf turns at its own moment (starting
  between 0.1 and 0.7, all turned by 0.85), some trees and clusters earlier than
  others, to one of its species' two hues. Oak turns dull gold to russet, maple orange-red to red, birch golden yellow,
  elm yellow to ochre, poplar yellow to amber. The atlas's light and shade carry over,
  and past 0.85 the leaves brown.
- `leaf_fall` (0 to 1): the leaves then drop one by one, in their own order, until
  only branches and twigs remain. Their shadows thin with them, since the
  shadow-only child draws with the same material.
- Firs and spruces keep their needles and colour throughout.

`GRASS_LOOK_SEASON=autumn,leaf_fall` sets it for captures. For example, `0.4,0` is
early autumn, `0.75,0` its peak, `1,0.5` half fallen and `1,1` bare.

## Levels of detail and cost

- **Near level**: every twig and card, up to about 11,000 triangles.
- **Far level**: no twigs, half the cards at 1.4×, branches as three-point tubes, up to
  about 3,500 triangles. It takes over at 45 m (`TreeFactory.FAR_RANGE`), with an 8 m
  margin against flicker.
- **The switch is not dithered.** A dithered crossfade shaded every layer of leaves and
  cost a wood five times as much.
- **Shadows** always come from the far level, through a shadow-only child ("Shade").
  With low shadow settings (`tree_proxies`), the crown ellipsoid from
  `TreeLibrary.proxy` casts instead.
- **Picking** uses the same proxy, the trunk plus the crown as an ellipsoid.
- The proxy ellipsoid does not know the season: with `tree_proxies` on, a bare tree
  would still cast a full crown's shadow. Wiring seasons to the calendar should shrink
  or hide it with `leaf_fall`.

Cost of all trees at 3600×2025 under the Pristine look. Trees were shown and hidden
alternately within one run; the old trees were timed the same way, back to back with
an earlier version of the new ones, on a GPU shared with other programs, so compare
columns rather than absolute numbers:

| View | Old trees | New trees |
|---|---:|---:|
| Opening strategy view (90 m) | +9.9 ms | +5.9 ms |
| Woods by the river (60 m) | +17.4 ms | +7.6 ms |
| Meadow, 35 m | +1.3 ms | +3.5 ms |
| Camp, 40 m | +1.7 ms | +2.7 ms |

The cost is overdraw: the far level's half of the cards at 1.4× cover nearly the
near level's area. A third of the cards at 1.5× would cut it by about a quarter, at
the price of coarser crowns from above.

The bushier conifers (about twice the fir's fronds) cost nothing: drawing each flat far
card as one quad instead of two halved the far level's card triangles for every
species. Timed back to back with the trees before them (all trees shown and hidden,
under heavy load from other programs, so compare within a row): the conifers seen side
on +2.7 ms (was +2.7), the western woods +8.3 (was +9.5), the northern woods +3.4 (was
+4.6), the strategy view +4.7 (was +6.6).

To time trees, run `tests/grass_look_capture.gd` with `GRASS_LOOK_TIMING=1` and
`GRASS_LOOK_SUBJECT=trees`. Configs can switch tree shadows, the far level, the near
range, dithering and leaf lighting.

## Bushes

About 740 bushes grow over the map and the hills' first 30 m. They are decoration only:
no bodies, no effect on paths or building. They come in three kinds, each with three
variants (`scripts/bush_library.gd`):

| Kind | Height (m) | Across (m) | Form | Leaves |
|---|---|---|---|---|
| Squat | 0.6–0.95 | 1.5–2.3 | a low, dense mound, 7–10 stems leaning well out | oak's lobed leaves, like hawthorn |
| Waist-high | 1.0–1.35 | 1.2–1.7 | a rounded shrub, 6–9 stems | elm's oval leaves, like hazel |
| Wispy | 1.5–2.1 | 1.4–2.0 | a loose fountain of 6–9 thin whips arching over, small leaves sparse along them | birch's small leaves on dark (elm) bark, like willow regrowth |

A bush is grown as a small tree without a trunk. Its stems leave a small root crown, each
leaning to its own side and arching over, with side shoots into the crown. Leaf clusters
sit on short twigs from the nearest stem. The tree library draws them with the trees'
bark and leaf materials, so bushes share the trees' shading, seasons, wind and leaf
cards that turn toward the viewer.
- The leaf shader sways cards by the square of their height share, sized for trees (a
  tenth of a metre at a crown's top), and stems do not sway. A bush measures that share
  against three times its height (`sway_height`), so its leaves move a centimetre or so
  and stay on their stems.
- Near level: 790–1,860 triangles. Far level (from 52 m): 110–220.

**Where they grow** (`scripts/bush_layer.gd`): a candidate spot every 4 m, jittered.
Each spot may start a clump:
- in drifts, where a broad, warped noise field peaks;
- in a ring 3–13 m from the trees, so woods and lone trees gather an understorey at
  their edge;
- as the odd one out in the open (a 1.2% chance).

A clump is one to four bushes within 3 m, the first the largest; bushes may touch, never
stand inside one another. A slow noise field picks squat or waist-high, so neighbours
tend to match. Wispy ones favour the water's edge and wood edges, and are about a tenth
of all.

Bushes keep off water, the swamp, slopes over about 29°, the camp (28 m), trunks (3 m) and
other resources (2.5 m). Where a building, its doors or work spots, or a bridge takes the
ground, a bush gives way (drawn at zero scale) and returns if the ground is freed
(`update_clearings`, called with the terrain's own). Grass does not grow up through a
standing bush: the half of its crown's radius nearest the stems joins the grass
clearing mask, like a field stone, and tufts at its rim lean over it.

Planting takes about 50 ms at load, a clearing update about 1 ms. Drawn as detail
batches by kind and variant in 24 m cells, to 320 m. They cost about 1 ms of GPU time
from the strategy and overview cameras, which see them all, and nothing measurable in
the close and low views, where they hide grass behind them.

## Checks

- `tests/tree_library_test.gd` checks that every species, variant, form and level:
  - builds with both surfaces;
  - stays within its triangle budget;
  - stands its height;
  - finds its proxy.

  It also checks that the factory draws the chosen species, levels hand over at one
  distance, shadows come from the light level, and species spread over the real map by
  site.
- `tests/grass_look_capture.gd` with `GRASS_LOOK_TREES=gallery` plants every species,
  open and in a stand, at x 140–224 m, z 74 and 90. The `trees-row`,
  `trees-row-back`, `trees-top` and `trees-close` views frame them. `trees-side`,
  `trees-side-birch` and `trees-side-far` see the crowns at eye level, `conifers-side`,
  `conifers-far` and `conifers-top` the fir and spruce, and `orbit-0` to
  `orbit-7` walk round the maple and birch. `woods-west` and `woods-north` look at the
  real woods. `GRASS_LOOK_LEAF_TURN=0` shows the cards unturned.
- `tests/tree_library_test.gd` also checks that each leaf corner, taken back by its
  `CUSTOM1` offsets, lands on its card's spine. It also checks every bush: stems and
  leaves at both levels within budget, squat ones wider than tall, waist-high ones
  0.9–1.4 m, wispy ones thin and sparse, and leaves that sway only a little.
- `tests/decoration_test.gd` checks the planted bushes:
  - count and mix (a few wispy);
  - clear of the camp, water and trunks;
  - clumped, not spread evenly;
  - one slot each in their kind's batch;
  - no grass through them;
  - giving way to a cleared tile and standing again.
- `GRASS_LOOK_BUSHES=gallery` plants each kind's three variants in a row on clear
  meadow (x 181–189; squat at z −30, waist-high at −8, wispy at 14) and hides the
  planted ones. Views: `bushes-squat`, `bushes-waist`, `bushes-wispy` and
  `bushes-top`. `GRASS_LOOK_SUBJECT=bushes` times them.
