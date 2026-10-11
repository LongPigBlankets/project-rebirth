# Promotion rules: how a new module gets its research gate and its cost

Owner rulings of 2026-09-18. They are the inputs the promote mode for new modules needs
(`docs/asset-roadmap/11-tooling-order.md`, step 8): with them a catalog entry can be generated from the spec and
the built model instead of being written by hand. Everything generated this way is **provisional** and is marked so
in the catalog until the owner confirms it.

## 1. Research rule: rooms and practice, not a tech tree

A module unlocks by either route; the first one reached counts.

1. **The industry's room in the Workshop.** The Workshop takes tool rooms (`docs/design/buildings-and-modules.md`).
   Each industry has one: a Chemistry Room unlocks Chemistry modules, a Metallurgy Room metallurgy modules, and so
   on for power, manufacturing, agriculture and civic. Research done in that room pays the module's knowledge cost
   in that industry's domain. Higher rungs need a higher-grade room or more accumulated knowledge, never a different
   room.
2. **Practice in the same industry.** Running the recipes of other modules of the same industry builds the same
   knowledge. A settlement that runs its Retort G1 for long enough learns the Condenser and the Retort G2 without
   touching the Workshop. Practice counts toward every module of that industry, most toward the next rung of the
   ladder being run and toward modules that share a port class with it.

What the promote mode writes, from the spec alone:

| Catalog field | Value |
| --- | --- |
| `unlock.room` | `<industry>_room` from the spec's `industry` |
| `unlock.room_grade` | 1 for TL1–TL2, 2 for TL3, 3 for TL4, 4 for TL5 |
| `unlock.knowledge` | `{<industry>: n}` with n = 10 × grade × TL as a starting scale, to be balanced later |
| `unlock.practice` | `{"industry": <industry>, "prefer_ladder": <ladder>}` |
| `research` | the existing tech id of the rung below it (or of the ladder's installed G1) **until the room and practice system exists in the game**; this keeps new modules gated today |

The game does not have rooms or practice-based unlocking yet (`scripts/research_*`, `research` is a single tech id).
The `unlock` block is data for that system; nothing reads it today, and the validator only checks its shape.

### Workshop attachment amendment — 2026-09-29

The owner confirmed separate Mechanical and Electrical chains, each G1 TL2–3 and G2 TL4–5; Computer TL3 → HPC TL5; and Forge G1 TL2, G2 TL3–4, G3 TL5. See `data/catalog/workshop_room_ladders.json`. Therefore the generic `unlock.room_grade` table above must not be copied directly into these room chains: a chain-specific capability mapping is required before gameplay integration. Mechanical and Electrical may share the power research domain without becoming one physical room. No research behaviour is changed by the staged attachment art pass.

## 2. Cost rule: read the module, keep the ladder's theme, extend into component families

Order of evidence, strongest first:

1. **What the model is made of.** The build metrics already list the materials and their visible share
   (`coverage.views.*.shares`) and the triangle-weighted parts. Map them to goods:

   | Seen on the model | Good |
   | --- | --- |
   | brick, refractory | `brick` (refractory counts double) |
   | concrete plinths, pads | `concrete` |
   | black iron, riveted plate | `iron` at TL2–TL3, `steel` from TL3 |
   | painted shell, structural sections | `steel`, plus `frame` from TL4 |
   | stainless, polished alloy | `durable_alloy`; hot-zone parts `high_temperature_alloy`; busbars and windings `conductive_alloy`; bellows, hoses and seals `flexible_alloy`; rotors and casings that must be light `lightweight_alloy` |
   | copper | `copper_plates`, fine work `copper_foil` |
   | timber | `wood` |
   | glass panes | `glass` |
   | pipe runs and valve trains | `piping` |
   | cables, trays, junction boxes | `wire` at TL3, `electrical_components` from TL4 |
   | cabinets, HMIs, stack lights, sensors | `electrical_components` |

2. **What the machine is.** Capital components follow the equipment, whatever the model shows:

   | The module contains | Good |
   | --- | --- |
   | an electric drive | `motor` (one per drive) |
   | a blower, fan train or gas booster | `compressor` |
   | a pressure shell, drum, receiver or reactor | `vessel` |
   | a filter, scrubber, bag house or bed | `filter_media` |
   | gearing, cranks, rolls, runners | `moving_parts` |
   | general fittings | `parts` at TL2, `iron_parts` at TL2–TL3, `steel_parts` from TL3 |

3. **Where it is still ambiguous, keep the theme of the rung below** and step it up: the same goods in the next
   family (iron → steel → durable alloy; parts → iron parts → steel parts → moving parts; wire → electrical
   components), then add at most two new families per rung so the ladder reads as a progression rather than a new
   recipe each time.

Quantities, so that ladders stay comparable:

- **Size** sets the bulk: bulk goods (brick, concrete, iron, steel, wood) total about 4 per footprint tile at TL2,
  5 at TL3, 6 at TL4 and 7 at TL5, split by the visible shares above.
- **Components** are counted, not weighed: one `motor` per drive, one `vessel` per pressure shell, one `compressor`
  per blower train, `filter_media` 5 per filter stage, `piping` 5 per port that carries a liquid or gas,
  `electrical_components` 5 at TL4 and 10 at TL5, `wire` 5 at TL3.
- **A rung costs more than the rung below it**, in total and in its dearest good. Where the rule above does not give
  that, raise the dearest good.
- Costs are whole numbers in steps of 5, except counted components.
- Construction stays on the normal 48-hour, two-builder system unless the owner says otherwise.

Worked example, the burner ladder (3×3 = 9 tiles). Installed today, set by hand before this rule: G1 brick 20, iron 5 · G2 brick 15, iron 15, parts 5 · G3 brick 15, iron 20, parts 10 ·
G4 steel 25, parts 15, brick 10. The hand-set bulk is lighter than the 4–7 per tile above, so the scale needs the owner's eye
before it is applied widely. Under this rule G3 (TL4, forced-draught fan, recuperator shell, gas train) would
become brick 15, steel 20, steel parts 10, `motor` 1, `vessel` 1, `piping` 10, `electrical_components` 5; and G4
(TL5, oxygen skid, cooling skid, controls) steel 25, durable alloy 10, steel parts 15, `motor` 2, `compressor` 1,
`piping` 15, `electrical_components` 10. Those two are proposals, not changes: installed costs change only when the
owner approves them.

## 3. What stays a decision

Recipes, worker slots, storage and anything that changes the economy are never generated. The promote mode writes
`"allowed_recipes": []` and the status line says "Processing not configured", as the retort, burner, chamber and
lance rungs do today.

## Shared contracts and evidence

All three factories (power, retort, workshop) support `--new`. Mounted attachments and slot sections are catalogued with `placeable:false` and require an assembled preview. Promotion requires current source provenance and measured runtime evidence, retains explicit acceptance exceptions, and writes an acceptance sidecar including agent usage completeness and hashes of the staged and installed artifacts. See [shared contracts](shared-contracts.md) for the schema and limits.
