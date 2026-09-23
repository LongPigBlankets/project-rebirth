# Process Heat Recovery G2: concept pass

Concept pass for the second rung, from the brief `process_heat_recovery_g2` in
`docs/asset-workflow/batches/modules-2/briefs/thermal_chemical.json`, which stays the authority for geometry.

| Step | File | What it established |
|---|---|---|
| Brief | [brief.md](brief.md) | TL3 induced-draught heat main; budget agreed with the owner: one high generate plus up to two edits |
| v1 | [prompt-v1.md](prompt-v1.md), [review-v1.md](review-v1.md) | The steel T of ducts with actuators and cables, the slate-blue chamber and fan, the guyed stack and the cabinet all read at once; the inlet regressed to the arrangement the owner rejected in G1 build v7, because its G1 reference predates the rake ruling |
| v2 | [revision-v2.md](revision-v2.md), [review-v2.md](review-v2.md) | With the built G1 as reference, the rake is right: collars at the edge, outer two lidded, tines turning in to a manifold that ends in the outer tines. **Concept of record** |
| v3 | [revision-v3.md](revision-v3.md), [review-v3.md](review-v3.md) | Moving the fan's discharge made it slope and turned the cone into a dome; not adopted |

Where the brief overrides v2: the fan discharges horizontally into the chamber's side below the blue band, not onto
the cone.

- Model: `gpt-image-2.5-sunburst-2026-09-08` via `./tools/asset-image`, run in the owner's terminal; 1536x1024, high.
- Requests: 3 (1 generate with the G1 v4 concept as reference, 2 edits), no retries. Tokens 3,939 / 5,065 / 3,422.
- Images and request records: ignored `.asset-image/concepts/process_heat_recovery_g2/`.

**State:** concept iterated, awaiting owner approval before modelling.
