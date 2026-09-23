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

Images, and their request records with prompt, model, hashes and token usage, are in the ignored
`.asset-image/concepts/process_heat_recovery/` (`v1.png`, `v2.png`, `v3.png`, each with a `.json` record). They
are kept outside git under the media policy.

- Model: `gpt-image-2.5-sunburst-2026-09-08` via `./tools/asset-image`, run in the owner's terminal so the key never
  passed through the agent. 1536x1024, medium quality.
- Requests: 3 (1 generate, 2 edits), no retries. Tokens 1,240 / 2,729 / 2,648.
- Output SHA-256 prefixes: v1 `7ecd7ff09da4`, v2 `31a23aa9bdb7`, v3 `cd7e50d6f36c`.

**State:** concept iterated, source brief revised, awaiting owner approval before modelling.
