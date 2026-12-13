# Liquids: plan (agreed 5 December 2026)

The 16 catalogue goods with a volume unit that have no kit-built icon. 13 have an approved AI icon in
`art_source/goods_icons/ai/` ([references.png](references.png)). Water, Hot Water and Ultrapure Water
have none. Motor Spirit was the 17th: the owner removed it from the game on 6 December.

## Icons: follow each AI icon, as the metals did

Unlike the gases and chemicals, these AI icons do not use the shared canister, drum, bottle or beaker.
Each is its own object, so most need a new 3D part. Parts are shared within a family.

| Family | Good | Icon (from its AI icon) | Shared part |
| --- | --- | --- | --- |
| Fuel cans | Diesel | Yellow jerry can with the X pressing | jerry can |
| | Kerosene | Blue fuel can with a handle, a spout and a flame label | |
| | Solvent | Teal rectangular tin with a brass cap and a drop label | |
| Heavy oils | Tar | Galvanised bucket of tar with a drip and a puddle | |
| | Vacuum Residue | Saucepan tipping out thick brown residue | |
| | Oil Waste | Drip tray of dark oil with a sheen | |
| | Lubricant | Green oil can with a long brass spout and a drip | |
| Food and drink | Milk | Milk bottle with a blue cap, and a glass | glass bottle, tumbler |
| | Vinegar | Red wine-vinegar bottle and amber cider-vinegar bottle | glass bottle |
| | Vegetable Oil | Bottle with a sunflower label | glass bottle |
| | Carbonated Beverage | Orange and clear soda bottles and a red can | glass bottle, drinks can |
| | Beer | Green can and a foaming mug | drinks can |
| | Wine | Wine bottle and a glass of red | glass bottle |
| Waters | Water, Hot Water, Ultrapure Water | No AI icon: one Sunburst mockup each first (3 paid images, 1024 px, high quality), approved before building | |

One icon at a time, each with a comparison sheet against its AI icon, saved only after approval. Owner: physically
real shapes in the WPA look, never copying a reference's bad angles or illogical placements.

**Done:** Diesel (v2 approved 5 December): one can, one handle, a screw cap on a cut-off corner, rounder corners,
and an X meeting a pressed square ([diesel-v2.png](diesel-v2.png)). Version 1 (two three-handled steel cans,
[diesel-v1.png](diesel-v1.png)) was rejected. Kerosene (v3 approved 6 December): a cobalt round safety can, its lid opened by a lever on a pivot
bracket, a strap handle riveted to the dome and a flame filling its label ([kerosene-v3.png](kerosene-v3.png)).
Solvent (v2 approved 6 December): a dark teal F-style tin with gold seams and cap and a bare tinplate top
([solvent-v2.png](solvent-v2.png)). The fuel cans family is done. Tar (v1 approved 6 December): a galvanised bucket of tar with a drip over the rim, its
handle resting against the wall and a blob beside ([tar-v1.png](tar-v1.png)). Vacuum Residue (v2 approved 6 December): a saucepan full
to the brim, a smooth sheet spilt over its lip, and cream edge light on its rim and handle ([vacuum-residue-v2.png](vacuum-residue-v2.png)). Oil Waste (v1 approved 6 December): a steel drain pan of used oil with a V notch,
pressed slots and a cream-lit rim ([oil-waste-v1.png](oil-waste-v1.png)). Lubricant (v2 approved 6 December): a green pump oiler tipped to pour, with rolled rings
at its foot and shoulder, a brass pump and spout and a falling stream ([lubricant-v2.png](lubricant-v2.png)). The heavy oils
family is done.

Milk (v1 approved 6 December): a glass milk bottle with a blue crimped cap and a tumbler of milk in front of it
([milk-v1.png](milk-v1.png)).
Vinegar (v1 approved 7 December): red wine vinegar in a tall bottle with a grape label and cider vinegar in a round
bottle with an apple label in front of it ([vinegar-v1.png](vinegar-v1.png)).
Vegetable Oil (v1 approved 7 December): a clear bottle of golden oil with a knurled olive cap and a sunflower label
([vegetable-oil-v1.png](vegetable-oil-v1.png)).
Carbonated Beverage (v1 approved 7 December): a stubby orange-soda bottle and a tall clear-soda bottle under crown
caps, and a red drinks can with a cream band in front ([carbonated-beverage-v1.png](carbonated-beverage-v1.png)).
Beer (v2 approved 8 December): an opened green can, a quarter shorter than in the AI icon at the owner's request,
behind a panelled glass mug of beer with a foam head ([beer-v2.png](beer-v2.png); v1 [beer-v1.png](beer-v1.png)).
Wine (v1 approved 8 December): a green bottle with a red foil capsule and a plain label, and a glass of red standing
clear in front of it ([wine-v1.png](wine-v1.png)). Every liquid with an AI icon is now done; the waters remain.
Water (v1 approved 8 December): three droplets from its approved mockup ([water-v1.png](water-v1.png)). Bottled Water
(v2 approved 8 December): the water-cooler bottle from its approved mockup, made thinner at the owner's word
([bottled-water-v2.png](bottled-water-v2.png)). Ultrapure Water (v1 approved 8 December): the wash bottle
from its approved mockup ([ultrapure-water-v1.png](ultrapure-water-v1.png)). Hot Water (v2 approved 10 December):
the radiator from its approved mockup, its heat lines made larger at the owner's word and the radiator lower to fit
([hot-water-v2.png](hot-water-v2.png)). Every liquid is now done.

## Order

Diesel first. The Tripo session's Stale Diesel mockup (approved) is "the same yellow can, faded,
dented and rusted", so its build can start from this jerry can. Then the rest of the
families in the order above. The waters come last, after their mockups are agreed.

## Props

**Fuel cans (owner, 6 December): barrels**, not their own cans on pallets. Kerosene's is blue with a yellow top and a
yellow droplet on its middle and no label; Solvent's is its tin's teal with a brassy top like the tin's. Diesel's
follows the same scheme in yellow with a steel top and a navy droplet, and Solvent keeps a cream band with a navy
droplet like its tin's label (both mine). `FUEL_BARRELS` in `game_export.py`; `steel_drum` now takes `top` and
`band=None`. Six to a pickup, like the other barrel goods. Approved and saved 6 December:
[fuel-barrels.png](fuel-barrels.png).

**Heavy oils (owner, 6 December):** Lubricant in green plastic cans like the sodium hydroxide can (the canister),
Vacuum Residue and Oil Waste in brown drums. Mine: Tar in a black drum with a cream-edged dark droplet; Oil Waste told
apart from Vacuum Residue by a cream band and rust; Lubricant's cap in its oiler's brass and an amber droplet on its
label. `HEAVY_OIL_BARRELS` and `OIL_CANS` in `game_export.py`; the canister now takes `mark={'drop': ...}`. Six drums
or 93 cans to a pickup, like the other drum and canister goods. Approved and saved 6 December:
[heavy-oils-props.png](heavy-oils-props.png). The heavy oils family is done.


Agreed with the owner family by family once its icons are done, as for the metals. Likely starting
points: drums or IBC cubes for the oils, crates or cases for food and drink. Water and Hot Water have
no transport class in `goods.json`, so they may need no prop.

## Milk: notes from its AI icon (6 December; built as v1, approved)

- A classic glass milk bottle on the left: wide body, rounded shoulder narrowing to a neck, a thick rolled lip under a
  blue crimped crown-style cap (flat lit top with a cream highlight, pleated skirt with dark folds).
- Milk fills it to the top of the body, just under the shoulder: a cream oval surface showing through clear pale-blue
  glass; glass shows as a pale rim above the milk, round the neck and as a band at the foot.
- Light from the left: cream streaks down the left of the bottle and the glass, a sage-grey shade down the right of the
  milk.
- A straight-sided tumbler, slightly tapered, in front right, its base on the same ground, about 60 % as tall as the
  bottle and overlapping its lower right; milk to about 80 % with a cream oval top, a glass rim band and a thick base.
- Realism checks: the tumbler must stand beside the bottle (not intersecting), both bases on the ground; the cap is a
  real crimped cap, its pleats regular.


## Vinegar: notes from its AI icon (7 December; built as v1, approved)

- Two clear glass bottles. On the left, a tall bottle of red wine vinegar (about 3.3 times as tall as it is wide), with a
  long, gently tapering shoulder into a narrow neck and a bead under a plain wine-red screw cap. The vinegar fills it
  into the neck.
- In front of it to the right is a squat, round-shouldered bottle of cider vinegar (a Boston round, about 1.15 times as
  wide), with a short neck and a gold screw cap. The vinegar fills it into the shoulder.
- Cream paper labels wrap both bottles. The red bottle's is printed with a cluster of six purple grapes on a green stem
  and leaf, the amber bottle's with a red apple, a brown stem and a green leaf. The prints are traced off the AI icon
  into `parts/prints_vinegar.json`.
- The light comes from the left:
  - a pink strip on the red vinegar, a cream strip above the amber's label and a yellow one below it;
  - cream strips on the bare glass of the necks;
  - one flat shade band down the right of each liquid, label and cap, where the AI icon has it.
- There is no grey glass rim: the vinegar shows right up to the outline, as it does through clear glass.
- Realism check: in the AI icon the amber bottle stands only about 0.25 bottle widths in front of the red one, which
  makes the two cut into each other. Here it stands 0.42 in front, so they only touch in the picture, and both bases
  are on the same ground.
- The side gaps at 60 px are 12 px, against 14 in the AI icon. Two upright bottles cannot be wider without squashing
  them.

## Vegetable Oil: notes from its AI icon (7 December; built as v1, approved)

- One clear glass bottle (2.2 times as tall as it is wide). It has a straight body, a round shoulder and a short neck
  with a bead under a knurled olive-green screw cap. The cap has a lit top with a pale glint and dark ribs round its
  side.
- Golden oil fills it to where the shoulder meets the neck, so only the neck shows bare glass.
- A cream paper label carries a sunflower: one ring of pointed yellow petals round a brown centre. It is traced off the
  AI icon into `parts/prints_vegetable_oil.json`.
- The light comes from the left:
  - a cream wedge on the upper left of the shoulder;
  - a half-shade band from 28 degrees right, with a darker one from 47 degrees;
  - a darker band down the left edge and across the foot.
- The raised bottom (punt) shows through the oil as a pale oval.
- It is built with Vinegar's labelled bottle, now a shared function (`rb_label_bottle`), and Vinegar still builds
  byte-identical.
- The side gaps at 60 px are 17 px, against 19 in the AI icon. One upright bottle cannot be wider without squashing it.

## Carbonated Beverage: notes from its AI icon (7 December; built as v1, approved)

- Three things: a stubby orange-soda bottle, a taller clear-soda bottle behind it to the right, and a red mini can
  with a cream band in front between them. Both bottles have crown caps (cream and pale teal), so Milk's crown cap is
  reused.
- Placement from where their bottoms stand: the clear bottle 0.31 bottle widths behind the orange, the can 1.03 in
  front. Nothing cuts into anything else.
- The clear soda has three bubbles, each with a cream glint and a dark shadow on its lower right.
- The can's band path is traced off the AI icon; it has a bare aluminium bottom, a seamed lid and a ring pull.
- Realism check: the AI icon draws the can from about 23 degrees but the bottles from about 10. All three share the
  10-degree camera here, so the can's lid is a thin ellipse.
- The side gaps at 60 px are 11 px, against 14 in the AI icon.

## Beer: notes from its AI icon (7 December; built as v1, v2 approved)

- Two things: a tall green drinks can, opened, and a panelled glass mug of beer with a thick base, a handle and a
  head of foam, standing in front of the can to its right.
- The can is Carbonated Beverage's, painted green, with the opened mouth printed on the lid.
- The foam mounds over the rim in lobes; one runs down the left side. Built lower than the AI icon's, so it rests
  on the beer.
- Version 1 kept the AI icon's can height. The owner asked for the can 25% shorter; to keep the frame filled the mug
  moved left and turned 30 degrees (handle back-right). Its foam now covers the right side of the can's top.

## Wine: notes from its AI icon (8 December; built as v1, approved)

- Two things: an opaque green wine bottle with a red foil capsule and a plain cream label, and a stemmed glass of red
  wine standing in front of it to the right, its bowl overlapping the bottle in the picture.
- Where the glass's foot stands lower than the bottle's in the AI icon puts it 0.82 bottle widths in front; at that
  distance the bowl clears the bottle, so the AI icon's placement is kept.
- The glass's left glint turns pink where it crosses the wine's surface, as in the AI icon.
- The side gaps at 60 px are 14.8 px, against about 13.5 in the AI icon: one tall bottle.

## Waters: mockup briefs (8 December; awaiting the owner)

- Black Water (a beaker) and Sour Water (a rusty drum) already have AI icons, and the set's lab glass is taken
  (beakers, jars, a reagent bottle, test tubes, an IV bag), so each water gets its own clear object.
- Water ([water-brief.md](water-brief.md)): one 19-litre water-cooler bottle, pale blue, ringed, blue cap.
  References: the Milk and Carbonated Beverage AI icons.
- Hot Water ([hot-water-brief.md](hot-water-brief.md)): one orange enamel stovetop kettle with steam from its
  spout. References: the Lubricant and Kerosene AI icons.
- Ultrapure Water ([ultrapure-water-brief.md](ultrapure-water-brief.md)): one laboratory wash bottle with its
  bent delivery tube. References: the Milk and Vegetable Oil AI icons.
- Each: one Sunburst request, 1024 x 1024, high quality, transparent, seen from about 10 degrees (the icons'
  camera), no dots. Dry runs pass; nothing generated.
- Generated 8 December on the owner's word (three paid requests, one each, none repeated):
  [water-mockup-v1.png](water-mockup-v1.png), [hot-water-mockup-v1.png](hot-water-mockup-v1.png),
  [ultrapure-water-mockup-v1.png](ultrapure-water-mockup-v1.png); sheet [waters-mockups-v1.png](waters-mockups-v1.png).
  Request records are in `.asset-image/<good>/` (ignored by Git). Awaiting the owner's verdict.
- Owner on the three (8 December): the water-cooler bottle becomes the icon of **Bottled Water** (already a game
  good, `bottled_water`: the bottle a settler fills and drinks from, today drawn in code), so it is approved for
  that good. Ultrapure Water's wash bottle is approved. Hot Water is to be a **residential radiator**, and Water must
  be different: **three droplets, the front one bigger**. New briefs:
  [water-brief-v2.md](water-brief-v2.md) (references: the Milk AI icon and the bottle mockup, for the water colours)
  and [hot-water-brief-v2.md](hot-water-brief-v2.md) (a cream cast-iron column radiator of seven sections on feet, a
  brass valve with a red handwheel, three orange heat lines; references: the Lubricant and Kerosene AI icons).
  Dry runs pass; the two paid requests await the owner's word. Bottled Water and the waters are now four icons.
- Generated 8 December on the owner's word (two paid requests): [water-mockup-v2.png](water-mockup-v2.png) (three
  droplets) and [hot-water-mockup-v2.png](hot-water-mockup-v2.png) (the radiator); all four on
  [waters-mockups-v2.png](waters-mockups-v2.png). The radiator came out narrower than briefed (about 1.15 times as
  wide as tall) and its heat lines look like small flames. Awaiting the owner's verdict.
- Owner approved the droplets and the radiator mockups (8 December) and Water v1 (built from the droplets).
