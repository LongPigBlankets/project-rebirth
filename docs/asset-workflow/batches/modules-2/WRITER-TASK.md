# Writer task: how to produce one group of component briefs

You are writing engineering design briefs for modules and buildings of Project Rebirth, a 3D strategy game about
rebuilding industry after an apocalypse (comparable to Captain of Industry). A later agent flow builds a 3D model from
each brief, so a brief must be concrete, physically credible and consistent with the rules.

Your prompt names **one group**. Write only that group's file.

## 0. Save early, extend as you go

**Write your output file as soon as you have two or three modules, then append the rest in further edits.** On
2026-09-18 nine writers were lost to a session limit having read everything and written nothing. Never hold a whole
group in your head until the end. Re-running the validator after each save is cheap.

## 1. Read, in this order

1. `docs/asset-workflow/batches/modules-2/DESIGN-RULES.md` — the rules and the field list. Follow it exactly.
2. `docs/asset-workflow/batches/modules-2/example-brief.json` — one brief in full. Match its depth and tone.
3. `docs/asset-workflow/batches/modules-2/context.json` — port classes and allowed heights, materials allowed per
   technology level, industries, contracts of installed modules you must dock with, the ladder registry, goods ids.
4. `docs/design/buildings-and-modules.md` — the owner's intent for every ladder. Read the sections for your group.
5. Search `docs/design/goods-recipes-catalogue.md` for your module names to see what flows through them.

Read further only where your group's row says so. Do not read the other groups' sources.

## 2. Write

Output file: `docs/asset-workflow/batches/modules-2/briefs/<group>.json`

```json
{"family": "<group>", "modules": [ { ...one brief per module, every field from the rules table... } ]}
```

Requirements, all enforced by the validator or by the later build:

- Every field in the rules table. **2–10 components** per brief, each with real dimensions in metres and a compass
  place; 10–15 only where a higher technology level or grade earns it, never at TL2 or TL3. Group small fittings into
  the assembly they belong to (a valve train, a gauge board, a pipe run with its supports are each one component).
- Every port traced in a `circuits` line. Where a brief has no ports, write one circuit line saying how goods or
  people reach it.
- Materials only from `context.json` → `materials`, and only those allowed at that brief's technology level.
- The technology level's required accent on a named component, or an `accent_waivers` entry with a real reason.
- Industry paint (material `blue`) high up and modest in area; set `paint.none_reason` where nothing is painted.
- No roofs on modules, no fire equipment, no computers (except where your row allows), no electricity ports.
- Rungs of one ladder share footprint and ports; each rung differs visibly from the one below in at least two of
  hero scale, material era and accent count, and has its own silhouette.
- Base each rung on one real machine or structure and era, and name two or three references (maker, works, handbook).
- `carries` lists goods ids from `context.json` → `goods`; write `new:<id>` for a good the catalogue lacks.
- `capital_components` must be goods ids that exist in `context.json` → `goods`.
- `open_questions`: only real decisions for the owner. Do not pad.

## 3. Validate

Run `python3 tools/component_briefs.py validate` from the worktree root. Fix every line that starts with **your**
file name until your file reports no problems; other files' lines are not yours. Keep the file valid JSON.

## 4. Rules of engagement

Work only in the worktree you were given. **Do not run any git command, do not edit any file except your own output
file, do not run Blender or Godot.** If a rule and your engineering judgement conflict, follow the rule and say so in
`open_questions`.

Final message, short: the file path, the ids written, your file's validator result, and the three most important open
questions for the owner.

## 5. The groups

| Group | File | Modules |
|---|---|---|
| `thermal_chemical` | `briefs/thermal_chemical.json` | Process Heat Recovery G1 · Furnace G2 · Boiler G2 · Heat Battery G1–G4 · Electrolyser G1–G3 · Carbon Source G2 |
| `process_column` | `briefs/process_column.json` | Column chassis G1–G3 · Fractionating Tray G1–G4 · Contactor G1–G4 · Reactor G1–G4 |
| `separation` | `briefs/separation.json` | Condenser G2 · Separator G1–G4 · Liquid Filter G1–G4 · Particulate Filter G1–G4 |
| `mechanical_power` | `briefs/mechanical_power.json` | Ventilation G2–G3 · Cooling G2 · Casting Mould G2 · Crusher G1–G2 · Water Pump G2–G3 · Weir gate · Transmission G2–G3 · Gas turbine G1–G2 · Generator G5–G6 |
| `forming_a` | `briefs/forming_a.json` | Press G1–G4 · Machine Tool G1–G4 · Joining G1–G4 |
| `forming_b` | `briefs/forming_b.json` | Additive Works G1–G4 · Surface Treatment G1–G4 · Cleanroom G1–G4 |
| `workshop_craft` | `briefs/workshop_craft.json` | Workshop G3 · seven Workshop rooms · Smithy · Digester · Brewery |
| `civic_storage` | `briefs/civic_storage.json` | Housing G2–G4 · Dense Housing G1–G3 · Dry Storage G2–G3 · Liquid Storage G1–G3 · Gas Storage G1–G3 · Frozen Storage · Public toilets |
| `defence_farm` | `briefs/defence_farm.json` | Arsenal · Surveillance G2–G4 · Fortification G2–G3 · Manned Defences G1–G4 · Training Grounds G1–G3 · Farm G1–G5 |
