# Asset review: Process Heat Recovery G1 / concept v1

- Reviewer and whether independent of the builder: Claude (coordinator), who also wrote the prompt — not independent.
- Reviewed files and render viewpoints: `.asset-image/concepts/process_heat_recovery/v1.png` (record `v1.png.json`),
  left: elevated south-west three-quarter; right: north-east.
- Brief requirements checked: `brief.md` and the source component brief `process_heat_recovery`.

## What works and must be kept

- **Exposed brick drum with four iron hoops and a domed crown.** Reads unmistakably as TL2. This settles the
  ambiguity in `brief.md`: the hero is exposed brick, and the drum flank is *not* clad in lagging and sheeting.
- **Square lagged ducts with glowing square mouths** on three faces, banded sheeting, iron support legs under each.
  The outlets read as heat outlets at a glance.
- **Square brick stack with iron bands and a counterweighted cap** — a strong far-zoom silhouette.
- **Damper chain wheels and chains** where each duct meets the drum; **pyrometer board** with two brass dials at chest
  height on the south-west; the worker gives a usable scale (mouth sill at hip height, dials at chest height).
- **Clean-out doors low on the north flank**, visible in the north-east view.

## Defects (location and correction)

1. **Pad is not the footprint.** Left: an irregular polygon with cut corners; right: a long rectangle. Must be one
   square 6 x 6 m pad in both views, the worker about 0.3 of its side.
2. **Ducts are too long.** Mouths sit well beyond a 6 m pad; they should run about 1.4 m from the drum flank to a
   mouth flush with the middle of each pad edge.
3. **Header is not joined to the drum.** Right view: it runs along the north past the drum with no nozzle into it.
   Needs a short nozzle from the drum's north flank into the header, with an expansion joint collar.
4. **The east "mitred expansion bend" turns down into a brick base** (left view) and reads as one more branch into the
   ground, corrupting the count the model exists to show; the right view has flanged caps at both ends instead.
   **Brief change:** drop the end bend. The header is straight, with a bolted round inspection door at the west, a
   blind flange at the east, and the expansion allowance in the collar at the drum nozzle.
5. **Branch count differs between views** (two in the left, four in the right; three were asked for), and the branches
   **land on pedestals on the pad** rather than turning down into the ground. Needs exactly three branches in both
   views, each entering a round collar set into a sunken concrete kerb along the north edge, and three blanked
   pads with their cover plates bolted flat.
6. **Header and branches read as rusty copper**, which the style guide warns against. They should be banded thin
   sheet cladding in flat, matte muted-orange paint (heat class `ed9753`), not bare corroded pipe.
7. **An unexplained ventilator cupola** sits on the dome crown. Remove it; the stack is the only vent.
8. **Stack placement.** It stands on the pad beside the drum, not on the crown as the brief says — and that is the more
   credible structure (a 7 m brick stack does not belong on a brick dome). **Brief change:** the stack stands on the
   raft at the north-east, joined to the crown by a short brick-lined flue, which v1 does not show. Add the flue.
9. **Paint.** The dome reads as dark grey lead, not muted slate blue, and the narrow band beneath is absent. Minor:
   in game the tint is the shader's, but the concept should show where it goes — cap and band only.

## Decision

Revise. v2 is an edit of v1 that keeps everything under "What works" and fixes defects 1-9.

- Footprint/scale: fails (1, 2). Ports: west, south and east positions right, mouth size and sill plausible.
- Silhouette: excellent at both distances.
- Measured LOD, surfaces, textures, automated checks: not applicable to a concept.
