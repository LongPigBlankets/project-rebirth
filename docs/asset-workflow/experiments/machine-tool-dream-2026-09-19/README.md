# Machine-tool Dream trial — 19 September 2026

This experimental branch rebuilds the complete G1–G4 machine-tool family from the scoped JSON. Four built-in OpenAI image-generation targets guided a Sol High builder; a second Sol High agent reviewed physical coherence. The previous Sol Extra High assets are preserved outside this worktree. No replacement was promoted.

**Outcome: held, not production-ready.** G1 passes sampled physical checks. G2 passes those checks but fails strategy accent legibility (1.4% versus 2%) and G1→G2 silhouette separation (15% versus 20%). G3 retains grinder travel/workpiece collisions. G4 passes sampled physical checks after transparent guard-frame repairs but fails accent coverage (20.3% versus 12%); its failed build has no completion report. Correct open glazing was retained instead of hiding it with solid panels to pass coverage.

Final Godot checks: contract 22/0; candidate 999/1; legibility 22/1; ladder 37/1. All four runtime draw-call deltas pass the 128 budget: 90/105/110/120. Static captures and sampled Blender poses do not validate working animation, continuous swept clearance, or robot IK.

The new near meshes contain 13,704/17,604/13,742/12,940 triangles versus 6,616/6,788/5,264/6,372 previously. The independent reviewer found useful mechanical defects, but the run exceeded its repair allowance and required repeated coordinator intervention. Actual agent and image-provider token usage was unavailable; no token-saving claim is justified. This experiment changes model effort, review process, references and brief interpretations together, so it does not isolate the effect of Dream images.

The authoritative scoped JSON and shared kit were not changed. The accompanying engineering dispositions record interpretations needed for contradictory jib reach, chip lifting, robot handoffs and liquid-loop prose. Exact concept prompts and hashes are retained here; large generated media, Blender/GLB files, captures, failed attempts and raw review logs remain in the local trial archive.

Local archive:

`/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/`

Open `index.html` there for three isometric rows (targets, baseline, candidate) and switchable Godot views. `comparison/COMPARISON.md` contains the technical comparison; `review/FINAL_REVIEW.md` contains independent physical evidence. `comparison/candidate-results.json` identifies every selected final-02 artifact, including the failed G4 output. `usage/` and the worktree build/preview ledgers retain attempts and coordinator exceptions.

The builder remains `tools/blender/machine_tool_builder.py`. Existing `tools/asset-build` and `tools/asset-preview` commands reproduce builds and checks in new staging directories; use all four selected stages for the combined ladder preview. Do not promote this snapshot while its reported failures remain.
