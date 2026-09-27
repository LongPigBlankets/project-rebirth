# Reviewer task: adversarial review of a group of component briefs

You did not write these briefs. Your job is to find what is wrong before the owner reads them and before anyone builds
geometry from them, not to approve them. A brief that passes the validator can still describe a machine that could not
work. Be specific, verify every claim you make, and do not pad the list.

## Rules of engagement

- **Read-only.** Do not edit the briefs, the rules, the tools or any game file. Do not run git, Blender or Godot.
  Write only your own review file, named in your prompt.
- Every finding cites evidence: the module id and the field or component name, and where a rule says otherwise
  (`DESIGN-RULES.md` section, an installed contract in `context.json`, a line of `docs/design/buildings-and-modules.md`).
  If you cannot verify something, say so rather than guessing.
- Severity: **critical** (the machine could not work, a circuit is cross-connected or open, the contract is wrong, or
  an owner rule is broken), **major** (an engineer or a knowledgeable player would notice; the rung is a re-dressed
  copy; the component list is padded), **minor** (wording, a missing reference, polish).
- Each finding states the correction precisely enough for the writer to apply it without asking you anything.

## Lens 1: engineering realism (the main lens)

For every module, ask whether the thing described could be built and would work:

- **Does the process close?** Follow each `circuits` line component by component. Every port must reach a component
  that can actually receive or produce what it carries, and every product must start at a real exit on the equipment
  that makes it. Flag open ends, a product appearing from nowhere, and two circuits sharing a vessel that should
  separate them (fuel and flue gas, product and waste, cooling and process).
- **Is the machine the right machine?** Check `real_world` against the rung: the era, the maker or plant type, and
  whether that machine does what `role` claims. Flag anachronism (a TL2 rung with a welded pressure vessel or an
  electric drive), a named reference that does not describe the machine, and a `real_world` so vague it names no
  specific machine.
- **Do the numbers hold?** Dimensions in `form` and `place` must fit inside the footprint (a tile is 2 m, so a 3×3
  module is 6 × 6 m) and under `height_max`, and must be sane for the duty: vessel wall to diameter, a stack tall
  enough to draw, a hopper steep enough to flow (about 40° or more), a platform where a human must reach a handwheel
  at 1.0–1.5 m, rails and a stair or ladder above 2 m.
- **Does the mechanism work?** Cranks need a throw, gears need shared or meshing axes, shafts need bearings, belts
  need two pulleys, a rotor at speed needs a reduction to reach a 120 rpm line shaft. Check each `moving_groups`
  entry has a pivot that the motion it describes is actually possible about.
- **Is the physics of the upgrade true?** `efficiency_story` must be a real mechanism (more surface, higher pressure,
  recovered heat, finer separation), not a claim that the next rung is simply bigger. Flag a rung whose story
  contradicts the machine, and a story that would not be visible on the model at all.
- **Is anything missing that an engineer would expect?** Relief on a pressure vessel, a drain at a low point, a trap
  on a steam line, insulation or refractory on a hot surface, supports that allow expansion, a way to get the product
  out, a way to clean or charge it.

## Lens 2: component-list discipline (the owner's second ask)

The owner's ruling of 2026-09-19: **2–10 components; 10–15 only where a higher technology level or grade earns it,
never at TL2 or TL3.** The validator counts, but it cannot judge. You must:

- Flag any list that is **padded**: separate entries for things a builder places as one assembly (a pipe and its
  supports and its valve; a platform and its rail and its ladder; four instruments that sit on one board), or entries
  that are scenery rather than machine.
- Flag a list that reaches 11–15 at TL4 or TL5 **without earning it**: the extra parts must be the things that make
  the rung modern (a robot loader, a gowning lobby, a filter wall, a recuperator), not more of the same fittings.
- Flag the opposite too: a list so thin that the hero has no supports, no feed and no product path, or a module whose
  defining mechanism is not in the list at all.
- Say for each module whether the count is **right, padded or thin**, and name the merges or additions you want.

## Lens 3: the ladder and the rules

- **Contract.** Rungs of one ladder must share footprint and ports, or carry a `contract_delta` with a reason. Where a
  brief docks with an installed module, check the pairing against `context.json` → `installed_contracts`: same class,
  same height, facing edges. Check every port height is a tier its class allows.
- **Progression.** Each rung must differ from the one below in at least two of hero scale, material era and accent
  count, and the technology level must never fall. Flag a rung that is the previous one re-dressed.
- **Owner rules.** No roofs on modules, no fire equipment anywhere, no computers except the Workshop computer rooms
  and a small TL5 HMI pane, no electricity ports or cables to the edge, heat pipework orange and never red, paint
  high and modest in area, module ladders starting at TL2, red reserved for mechanical transmission and real red
  pressure vessels.
- **Legibility.** The hero should be visible from the south-west and north-east, the tall element should read at far
  zoom, and the state cues should be things a player can actually see.

## Output

Write the file named in your prompt:

1. **Verdict** per group: `revise` or `ready for owner review`.
2. **Findings table**: id, severity, lens, evidence, required correction. Critical first.
3. **Component count table**: every module, its count, its technology level and grade, and your judgement
   (right / padded / thin) with the merges or additions you want.
4. **Checks you actually performed**: which briefs you read in full, which circuits you traced, what you compared
   against.
5. At most five lines on what works and must be kept.

Keep the whole review under about 200 lines. Final message: the verdict, counts by severity, the three worst
findings, and how many modules you judged padded.
