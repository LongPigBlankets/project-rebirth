Current status: **G1 v7 and G2 v9 are approved and installed.** [G2 installation receipt](../../installations/gas-turbine-g2-2026-11-13/installed.json). Earlier entries below retain the review history.

Current status (13 November 2026): **G1 v7 is installed. G2 v9 has black ladders, charcoal walkways and yellow rail/edge accents, validated and awaiting owner approval.** See [G2 review](g2-review.md) and [exact source manifest](g2-review-manifest.json).

**13November2026:** G1 approved and installed ([receipt](../../installations/gas-turbine-g1-2026-11-13/installed.json)); G2 concept approved for modelling with recorded corrections. Historical review below retained.

# Gas Turbines — owner review, 12 November 2026

G1 is built and validated as a staged TL4 candidate; final appearance and installation approval are pending. G2 remains TL5 and has a modernised concept only, awaiting appearance approval before modelling.

G1 final artifacts:
- Editable source and GLB: `.asset-image/gas-turbines-2026-11-12/builds/gas_turbine_g1-v7/`
- Front/reverse Blender renders: `.asset-image/gas-turbines-2026-11-12/renders/v7/`
- Strict Godot preview: `.asset-image/gas-turbines-2026-11-12/preview-v7/`
- [Manifest](g1-review-manifest.json), [independent review](g1-geometry-review.md), [exact-hash receipt](g1-independent-review-v7.json).

G1 passes source reopen, bounds, port fitting, material/triangle budgets and colour coverage; independent saved-source access/mechanism checks are832 perLOD,2496 total. Godot passes36 contract,252 candidate,7 legibility and8 first-rung ladder checks. Terrain luminance contrast is0.15 against0.10 target; visible draw-call delta100 against128 budget. ThreeLODs are27946/17324/12562 triangles,20surfaces each. These are articulated rest-pose assets, not new gameplay or animation behavior. G2 is not yet a built rung; no G1–G2 silhouette comparison is claimed.

G2 final concept: `.asset-image/gas-turbines-2026-11-12/concepts/gas_turbine_g2-v2.png`. Owner requested appearance modernisation only, retaining TL5. See [modernisation prompt](gas_turbine_g2-modernisation.md) and [independent concept review](g2-modernised-concept-review.md). The image is an appearance reference; future modelling must seal the remaining hot-side mesh opening, provide an inlet-door landing and usable HRSG ladder exits, prove the stepped shaft connection and add neutral output protection. The separate Steam Turbine module completes the combined cycle.

Exactly3 approved paid image requests have completed: original G1/G2 pair plus one G2 edit. No automatic retries or extra variants. Prompts, reference hashes, commands and actual provider usage are preserved in concept-plan.json, g2-modernisation-plan.json and concept-usage.json. All earlier image/build/review versions remain available. No G1/G2 asset installation performed.
