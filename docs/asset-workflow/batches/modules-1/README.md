# Module candidate batch 1: rules and record

The rules that governed the first module batch (retorts, steam engine, turbines, hydro, shops, forming,
compressors, burners, process chambers, lances, generators, assembly). They were written in the ignored
staging folder `.asset-image/batches/modules-1/` and copied here unchanged on 2026-09-18 so they are
versioned with the builders (`tools/blender/*_builder.py`) and specs (`tools/candidates/*.json`) they govern.

| File | What it is | Status |
|---|---|---|
| [BRIEF.md](BRIEF.md) | Shared brief for every builder agent: hard rules, game conventions (metres, ports, heights, LODs, materials), engineering realism, phase 1 design template, and the owner lessons (connection forms, no roofs, composition, budgets +20 %, red is rare, drop-in ladders, no dangling pipes) | Rules |
| [BUILD.md](BUILD.md) | Phase 2: builder skeleton, candidate kit reference, build / render / preview commands, self-review | Rules |
| [GRADE-LANGUAGE.md](GRADE-LANGUAGE.md) | Visual technology levels TL1–TL5, separate from grade; industry paint by category; accent rules; proposed TL per rung | Rules (draft, piloted) |
| [REVIEWER.md](REVIEWER.md) | Adversarial reviewer protocol: read-only, evidence per finding, severities, three lenses, output format | Rules |
| [OWNER-FEEDBACK.md](OWNER-FEEDBACK.md) | Owner review round 1 and the general process-plant legibility standard | Rules (owner standard) |
| [checks/](checks/README.md) | `open_ends_check.py` (dangling pipe ends) and the cabinet-grey rebuild sweep record | Tooling and record |
| [COORDINATION.md](COORDINATION.md) | Coordinator's running log: contracts set per family, owner decisions with dates, incidents, install policy | Record, not rules |
| [design_summary.md](design_summary.md) | The owner's design summary the ladders came from | Reference |

## Reading these files

- Paths inside them that start with `.asset-image/` point to the ignored staging area on the owner's machine
  (per-asset designs, renders, previews, reviews and builds; about 13 GB). Those are not in git by design.
- The tracked copy here is the source of truth from now on. Edit rules here; refresh the staging copy from
  git when a new batch starts, not the other way round.
- Install file policy (owner, 2026-09-18): `.glb` into `assets/`, `_metrics.json` into `art_source/`,
  no `.blend` committed.
- Where the rules and the asset roadmap disagree, the owner's later ruling wins; the roadmap
  ([../../../asset-roadmap/README.md](../../../asset-roadmap/README.md)) proposes turning these rules into
  machine-checked form (`style_tokens.json`, spec validator, port fittings, coverage pass).
