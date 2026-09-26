# Revision task: apply the owner's rulings and the review to one group of briefs

You are revising briefs you did not write, against a review you did not write. Your prompt names one group. Edit only
that group's file.

## 0. Save as you go

Apply the changes in passes and **save after each module**, re-running the validator. Do not hold a whole group in
your head: a session limit costs only what is unsaved.

## 1. Read, in this order

1. `docs/asset-workflow/batches/modules-2/DECISIONS.md` — the owner's rulings. **These outrank the review.** Section 2
   and section 11 cancel or rewrite findings; do not re-fix anything section 2 voids.
2. `docs/asset-workflow/batches/modules-2/reviews/<group>.md` — your group's review.
3. `docs/asset-workflow/batches/modules-2/DESIGN-RULES.md` — the rules, now including connector areas.
4. `docs/asset-workflow/batches/modules-2/context.json` — `port_areas`, `adjacency_classes`, port classes, materials,
   installed contracts, goods.
5. Your group's brief file, `briefs/<group>.json`.

## 2. Do these, in order

**a. Convert ports to connector areas (every group).** Two or more connections of the same class on one module become
one area. Write them in a new `port_areas` list beside `ports`; a single remaining port stays in `ports`.

```json
"port_areas": [
  {"id": "feed_area", "kind": "in", "area": "pipe", "offset": [0, 1], "direction": "west",
   "connections": [{"id": "feed", "transport_class": "liquid", "carries": ["water"]},
                   {"id": "reflux", "transport_class": "liquid", "carries": ["new:naphtha"]}]}
]
```

- A `pipe` area holds six connections and takes liquids and gases together; `conveyor` and `chute` hold four each.
- **Inputs and outputs never share an edge.** Put them on opposite edges. If they must be adjacent, add
  `"adjacent_areas_reason"` to the brief saying what earns it.
- `heat`, `mechanical`, `molten_steel`, `hot_cast_steel` and `exhaust` stay single ports with their height tier.
- Update every `circuits` line to name the area and the connection, and update the component that used to serve the
  separate ports: a bank of spaced stubs is **one** component, which usually saves you a component elsewhere.

**b. Apply your group's review.** Every critical and major finding, unless `DECISIONS.md` cancels it. Minor findings
where they are cheap. If you disagree with a finding, fix nothing and record why in the brief's `open_questions`.

**c. Cut the padding.** The review names the merges. Two habits run through the whole batch: **a component spent on
paint** and **a component spent on lagging**, both of which belong in the `form` of the surface they sit on. Target
2–10 components; 10–15 only at TL4/TL5 or grade 3+.

**d. Group-specific rulings** in `DECISIONS.md` sections 3, 4, 7, 8, 9, 10 — earth materials, farm ports, the gas
spheres' red, the Reactor split, slot form grade, nuclear. Your prompt says which apply to you.

## 3. Validate

`python3 tools/component_briefs.py validate` from the worktree root. Fix every line naming **your** file until it is
clean. The validator now also checks connector areas, component dimensions against the footprint, and that a port
class and height has something to plug into. Keep the file valid JSON.

## 4. Rules of engagement

Work only in your worktree. **No git, no Blender, no Godot.** Edit only your group's brief file. Where a ruling and
your engineering judgement conflict, follow the ruling and say so in `open_questions`.

Final message, short: the file path, how many briefs you changed, your file's validator result, the findings you
deliberately did not fix and why, and anything the owner still has to decide.
