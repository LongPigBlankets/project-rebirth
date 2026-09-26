# Module batch 2: component briefs for everything still to build

A component brief is the text design of one module or building, written before any geometry: what it is for, the real
machine it copies, its contract (footprint and ports), its hero and tall element, every component with material and
place, the paths through it, where the paint and accents go, what moves, how it differs from the rung below, and the
capital goods it plainly contains. The briefs are the input of the build flow; nothing here is built yet.

| File | What it is |
|---|---|
| [DESIGN-RULES.md](DESIGN-RULES.md) | The rules a brief follows: owner rulings to 2026-09-18 and the checks the build tooling enforces later |
| [example-brief.json](example-brief.json) | One brief written out in full (Particulate Filter G2 · Cyclone) |
| `context.json` | Generated from the catalogs: port classes and heights, materials by technology level, industries, installed contracts, ladder registry, goods. Regenerate with `tools/component_briefs.py context` |
| `briefs/<group>.json` | The briefs, grouped so that one builder file can hold a group. Source of truth |
| `briefs/<group>.md`, [INDEX.md](INDEX.md) | Rendered for reading: `tools/component_briefs.py render`. Do not edit |
| [WRITER-TASK.md](WRITER-TASK.md) | What a writing agent is given: the shared procedure and the nine groups |
| [DECISIONS.md](DECISIONS.md) | The owner's rulings after the reviews, and which findings they cancel |
| [REVIEWER-TASK.md](REVIEWER-TASK.md) | What an adversarial reviewer checks: engineering realism, component-list discipline, the ladder and the owner's rules |
| `reviews/<group>.md` | The reviews. A brief is not ready for the owner until its group has one with no critical or major findings |

`tools/component_briefs.py validate` checks every brief: all fields present, ports on an edge tile of the footprint at
a height the class allows, goods that exist, no electricity ports, materials that exist and are allowed at the
technology level, the level's required accent, paint present from TL3, two to ten components (up to fifteen only by the documented exception), every port traced in
a path, technology level never falling along a ladder, two or more differences from the rung below, and none of the
things the owner has ruled out (fire equipment, roofs on modules, computers).

## What is covered and what is not

Covered: every fixed-footprint rung the backlog lists as not started, plus the seven Workshop rooms, because modules
unlock through their industry's room. Not covered, on purpose:

- **Pipes, ducts, chutes, conveyors, cables, rail and road** need the linear kit of roadmap document 5 (1×1 pieces
  chosen by their neighbours), not a module brief.
- **Vehicles** need the vehicle contract of the same document.
- **Cleanroom and Farm attachments** beyond what the chassis briefs describe, and the **dam** pieces, which already
  have specs in `tools/candidates/hydro.json`.
- The 35 candidates built in batch 1. They need migrating to the strict rules, not redesigning.

## How a build flow uses a brief

Use `python3 tools/component_briefs.py packet ID > /tmp/ID-packet.json` to give a worker one authoritative scoped JSON brief. Read [shared contracts](../../shared-contracts.md) before building: banks remain banks; attachments and slot sections need mount/socket contracts; named moving groups alone are only articulated geometry. Strict defaults, runtime measurements and source/usage evidence apply to this batch.

One agent per group file, in its own worktree; the coordinator alone edits shared files. **A writing agent saves its
file after the first two or three modules and extends it as it goes**: nine agents were lost to a session limit on
2026-09-18 having read everything and written nothing.

1. **Contract.** From `footprint`, `height_max`, `ports`, `port_areas`, `kind`, `slot_form`, `ladder`, `grade`, `tech_level`, `industry` write the rung
   into `tools/candidates/<family>.json` and register it in `data/catalog/ladders.json`; `capital_components` goes into
   the spec's `components` list, which seeds the provisional cost. `tools/validate_specs.py` must pass before Blender
   starts. A `contract_delta` in the brief becomes the ladder's `contract_delta` with its reason.
2. **Design check.** An adversarial reviewer reads the brief against `../modules-1/REVIEWER.md` before any geometry:
   does the mechanism work, do the paths close, is the rung different from its neighbours. Findings go back into
   the brief, not into the builder.
3. **Build.** Components become kit calls, in the order listed; `place` and `form` give positions and sizes,
   `materials` are kit material names, runs end at `port_back()`, `moving_groups` become pivot-local groups.
   Strict style enforcement is the default, so paint share, accent share, required accents and port clearance fail
   the build rather than a review.
4. **Preview.** `tools/asset-preview <id> --ladder` with the other rungs of the ladder; the brief's `hero`,
   `tall_element` and `differs_from_previous` are what the reviewer looks for in the captures.
5. **Promote.** `tools/asset-promote <id> --new` writes the provisional catalog entry and `docs/modules/<id>.md`.

The owner reviews per ladder, from the ladder sheet, with the brief's `open_questions` beside it.
