# Process Heat Recovery G1: concept pass

First run of the "dream, then iterate against it" flow: a Sunburst concept generated from the batch-2 component brief,
reviewed against that brief, and iterated twice by edit. The findings flow back into the **source brief**
(`docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json`, `process_heat_recovery`), which remains the
authority for geometry. The images are visual references, not engineering evidence.

| Step | File | What it established |
|---|---|---|
| Brief | [brief.md](brief.md) | Template brief, budget (1 generate + at most 2 edits, medium) and the brick-versus-cladding question |
| v1 | [prompt-v1.md](prompt-v1.md), [review-v1.md](review-v1.md) | Exposed brick reads as TL2, so the drum stays bare; an end bend on the header reads as an extra branch, so it goes; a stack on a brick dome is not credible structure |
| v2 | [revision-v2.md](revision-v2.md), [review-v2.md](review-v2.md) | **The brief's north side cannot be built**: a 1.70 m header in 1.30 m of space overhangs the pad and cuts into the drum |
| v3 | [revision-v3.md](revision-v3.md), [review-v3.md](review-v3.md) | A raised header puts the branch count in view; supports must not depend on the branch count |
| Owner review | this file, below | Right angles everywhere, brick heat channels at G1, and every branch ending in a bend down into the ground |
| v4 | [prompt-v4.md](prompt-v4.md), [review-v4.md](review-v4.md) | New generation at high quality (owner's request) from the revised brief: T-shaped brick channels, the rake of branches bending down into the ground, the stack flue underground, and a top-down plan in place of the north-east view |

Images, and their request records with prompt, model, hashes and token usage, are in the ignored
`.asset-image/concepts/process_heat_recovery/` (`v1.png` to `v4.png`, each with a `.json` record). They
are kept outside git under the media policy.

- Model: `gpt-image-2.5-sunburst-2026-09-08` via `./tools/asset-image`, run in the owner's terminal so the key never
  passed through the agent. 1536x1024; v1-v3 medium quality, v4 high at the owner's request.
- Requests: 4 (2 generates, 2 edits), no retries. Tokens 1,240 / 2,729 / 2,648 / 2,477.
- Output SHA-256 prefixes: v1 `7ecd7ff09da4`, v2 `31a23aa9bdb7`, v3 `cd7e50d6f36c`, v4 `c60596008062`.

## Owner review, 2026-09-23

> Heat recovery is about getting heat through underground pipes at 90 degrees / heat channels (G1 is allowed to use
> bricks / ceramic). [...] Other than the angles and the fact that the pipes don't end in a bend downwards it looks
> fine as a first attempt.

This matches the owner's rulings of 2026-09-18 (a long header with "flanged branches and then connections into the
ground", `docs/design/buildings-and-modules.md`) and the approved legacy Heat Source, whose three brick channels were
settled as a strict T on cardinal faces, "never a Y". What v3 got wrong, and how the source brief now answers it:

| v3 | Brief after the review |
|---|---|
| Ducts splay from the drum; the flue to the stack runs on a diagonal | Everything straight and square to the pad. The drum returns to the pad centre so west and east channels share one line through it and south is at 90°. The stack flue goes underground with one right-angle turn |
| Iron box ducts on legs, lagged and clad | Brick heat channels on the pad in the legacy Heat Source's section (1.28 m clear, arched, fireclay-lined), with sliding cast-iron dampers on counterweighted chains |
| Branches drop straight from the header onto flat base plates | Each branch leaves the header's south side through a flange and turns one 90° bend down into a round brick ground collar, facing the camera: a rake of 0-6 evenly spaced pipes, filled alternately west and east from the centre, with the plenum nozzle as the handle |
| Header 1.2 m bore with 150 mm lagging (1.7 m outside) | 1.0 m bore in a 100 mm fireclay lining, 1.2 m outside, still more than the six branches carry together; this is what lets the branches fit on the camera side |

The owner then described the inlet as "like a rake where there's many pipes coming out of the ground and meeting into
a bar then feeding into the main building": the header's ends stay closed, and the branches are evenly spaced along it
with the plenum nozzle in the middle as the handle.

**State:** concept iterated, owner reviewed v3, source brief revised to the review, v4 generated at the owner's
request and reviewed: it answers both points. Awaiting owner approval before modelling; nothing modelled.

## Blender build, 2026-09-23

The owner approved v4 and asked for the model "in the style that the gasholder, machining bench and other existing
modules" use. Builder `tools/blender/process_heat_recovery_builder.py` (candidate kit, strict style, the gasholder's
riveted bands and dome-panel technique, the machining bench's box fasteners and LOD shedding, the Burner G1 square
outlet casing); spec `tools/candidates/process_heat_recovery.json`; ladder `process_heat_recovery` registered in
`data/catalog/ladders.json` with G1 as its only rung. Staging and previews are in the ignored `.asset-image/`
(`builds/process_heat_recovery-v11`, `previews/process_heat_recovery-process_heat_recovery-v11`); nothing is installed.

| Build | Result |
|---|---|
| v1, v2 | Near LOD over the 18k cap (23.7k, 20.1k): the kit's icosphere rivets cost 80 triangles each. Box rivet heads and less repeated hardware |
| v3 | All strict checks pass. Review: the damper gallows crowd the drum from the south-west |
| v4 | Dampers moved 0.4 m behind the outlet casings; painted cap widened and the brief's band added (legibility needs 4 % industry hue at the strategy camera; v3 had 4.04 %). The cap panel, laid 12 mm over the dome, showed facets through it |
| v5 | Dome split into an iron brim and a painted crown on one row structure. First in-game preview |
| v6 | Legibility trial: heat channels in buff firebrick. It renders grey in the game and moved the mean luminance by 0.02 only; reverted to the approved red brick |
| v7 | Near / medium / far 15,912 / 7,900 / 4,020 triangles (caps 18k / 9k / 4.5k), 11 surfaces. Shown to the owner |
| v8 | Owner review of v7: the big unifying pipe was too large and hid the other pipes. The tines now rise from collars at the very north edge and curve in to a manifold nearer the centre; the manifold is 0.56 m against 0.40 m tines, its axis 1.35 m instead of 2.2 m, and it ends in the two outermost tines (a reducing elbow each side), with no dead end |
| v9 | Rebuild after the brief was updated to that ruling (identical geometry, current provenance). Near / medium / far 12,868 / 6,684 / 3,680 triangles, 11 surfaces |
| v10 | Owner review of v9: the inlet must show only the runs the player has connected, in every permutation, and at TL1-2 / G1 the pipework is weathered iron, not orange. The inlet became 24 switch parts (new shared contract). Stopped at the surface budget: brick piers and copings put three surfaces into every manifold run |
| v11 | Cast-iron pipe stools instead of brick piers. Worst state (all six connected) 15,036 / 7,620 / 4,216 triangles and 22 surfaces against 18k / 9k / 4.5k and 24. Six states rendered; in game the candidate test runs 451 checks with 0 failures, including every piece at every LOD and three applied states |

Measured on v11: paint 7.8 % side views, 8.2 % strategy (TL2 cap 10 %); brass accent 0.2 %; port bands 0.8 % (only
the three outlet throats, against a 0.75 % minimum); style problems none; `.blend` reopens clean. In game: asset contract test 22
checks and candidate asset test 160 checks (ports in all four rotations, LODs, materials, bounds, moving groups), 0
failures (451 checks from v11); metallurgy hue 7.6 % (sw) / 8.2 % (strategy).

**One strict check fails: ground contrast.** The model's mean luminance is 0.29 against grass at 0.29 (minimum gap
0.10; v7, with the big orange header, measured 0.30-0.31). Sampled in the capture, red brick sits at 0.23-0.28, the
firebrick texture at about 0.26 and iron lower; only the blue cap (0.42) stands above the grass, and the weathered-iron
pipework the owner asked for removed the orange (0.52). A TL2 brick-and-iron module cannot reach 0.39 without
changing its character, and the brick Burner family runs report-only legibility for this reason. The module reads at
the strategy camera by hue and silhouette. Promotion needs a passing preview, so this waits for the owner: accept a
declared legibility exception for this module, or change its materials.

Not in this build: the module interface that records which runs are connected and calls
`module_switch_parts.gd` (the game places the module with nothing connected); working damper and bleeder-cap motion
(named groups are rest geometry); promotion into the catalog.

## Installed, 2026-09-23

Owner: "module is fine, dont change the materials. Just wire the data model and the new module asset into the game.
Then create the animations." Build v12 (animation contract: dampers open while heat is relayed, the bleeder cap
flutters while relaying and lifts 35° when blocked; height limit 7.8 m for the open cap; legibility report-only by
that approval) passed the ladder preview (candidate test 13,818 checks, ladder 6, contract 22, legibility reported)
and was promoted with `asset-promote --new`: catalog entry, `assets/buildings/process_heat_recovery/`, and
[the module page](../../../modules/process_heat_recovery.md), which describes the gameplay wiring.
