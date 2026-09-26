# Asset review: Process Heat Recovery G1 / concept v3

- Reviewer: Claude (coordinator), who wrote the prompt — not independent.
- Reviewed: `.asset-image/concepts/process_heat_recovery/v3.png`, an edit of v2 (record `v3.png.json`).

## Fixed from v2

- The header stands fully on the pad and is joined to the drum by a short nozzle with a ribbed expansion collar.
- Three branches drop into collars along a concrete kerb, with three cover plates flat between them, in the
  south-west view.
- Header and branches are clean, flat, banded orange paint instead of rust-streaked copper.
- The dome cap reads muted slate blue.
- The header sits higher than the brief asked (about a 2.2 m axis instead of 1.5 m). **Adopted:** from the south-west
  camera the header, and so the branch count, now shows above and behind the drum instead of hiding behind it.

## Second finding from the concept: supports must not depend on the branch count

With v1's brick piers gone, v3's header stands on its three branch pipes. The model varies the branch count from zero
to six, so with no source connected the header would float. **Brief change:** two cast roller saddles on brick piers
at 1.8 m either side of centre, between the flange pads, plus the fixed anchor at the plenum nozzle. The saddles carry
the header at every branch count, and a branch never supports it.

## Where the brief overrides v3

- **The stack.** v3 left it at the north-east beside the header's east end. The plan check in `review-v2.md` shows the
  north-east pocket is 0.47 m deep, too small for a 0.9 m stack. The brief puts it in the **south-east corner**.
- **Pad size.** The concept pad is still about 1.3 times too large against the worker. The brief's 6 x 6 m and
  3.0 m drum stand.
- **The right-hand view** drifted to a second view from the south and no longer shows the north side. The north side
  is checked in v1's north-east view and in the plan arithmetic, not here.

## Decision

Concept iteration stops here: the three-request budget is spent, and the remaining differences are ones the Blender
build takes from the brief, not from the picture. The source brief `process_heat_recovery` is updated with every
change above and validates. Next gate: owner approval of the concept and the revised brief, then modelling.
