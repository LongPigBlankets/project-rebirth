# Latrine recovered Blender source — independent review

## Current verdict — build-v4 / preview-v5

**Pass for the recovered-source candidate. Both previously reported blockers are fixed.** Independently re-read the builder, candidate specification, build-v4 source-check/metrics and completed preview-v5 reports; visually inspected its SW, NE, strategy and lineup review sheet. No new tests or renders were run by the reviewer. This is a technical review, not a claim that live installation has occurred: preview-v5 explicitly used an isolated project copy.

- **L01 fixed:** two side bearing plates and two transverse bearers now connect the roof assembly to the wall/frame. Side plates at x ±0.68, y 2.36, dimensions 0.12 × 0.18 × 1.56 m, with 0.12 rad pitch, overlap the roof underside by approximately 8 mm and the side wall tops by approximately 70 mm. The rear posts now extend from 0.12 to 2.40 m and overlap the plates at their rear bearing locations; front posts also intersect their plates. The supplied render preserves the original roof silhouette and front ventilation gaps. The extra transverse bearers tie the side supports together.
- **L02 fixed:** the retort runtime material path retains the shared timber/iron materials. The new render is visibly lighter while retaining natural timber. Strategy luminance is 0.43 against ground 0.28 (about 0.15 separation); SW luminance is 0.41 against ground 0.30. Strict legibility remains enabled and passes, 5 checks/0 failures. Style metadata maps `Retort_Timber` to `Shared_Timber` and `Retort_Fittings` to `Shared_Iron`, with no style problems.
- **Recovery invariants preserved:** local-centre rotation code is unchanged, door/step remain south (+Z), the floor/sleeper and wall/floor joints remain connected, and bounds are unchanged. All LODs fit the 2 × 2 m plot and 2.7 m height limit.
- **Source completeness:** fresh-reopen source-check passes with **77 / 59 / 41 editable objects** (near / medium / far), exactly four more per LOD for the two plates and two bearers. There are 15 packed images. Triangle counts are 3388 / 708 / 492 with two surfaces each, within declared budgets.
- **Validation evidence:** import and capture pass; asset contract 36/0, candidate asset 38/0, strict legibility 5/0 — **79 checks, no failures**. No unresolved finding from this scoped latrine review remains.

Final evidence root: `.asset-image/remaining-2026-11-07/latrine/`, source `build-v4`, render/report `preview-v5`. Reviewed Blender SHA-256: `c352b883bf0bfb9cb74ca55c51ae73c4221d925ff9b08233d5ed8fb79a09818f`; reviewed GLB: `52f32462a06ecdaa613a35046f4cae0f167a986a763b2a189cb42e4f99ab526f`.

The earlier review below is retained as history; its hold and requested corrections are superseded by the pass above.

---

# Historical review: build-v2 / preview-v3

Reviewer: independent batch design reviewer, 2026-11-07. Scope: `scripts/latrine_factory.gd`, `tools/blender/latrine_source_builder.py`, build-v2 metrics/source-check, and completed preview-v3 review sheet, reports and legibility log. No new build, render, installation or test was run by this reviewer.

## Verdict

**Recovery fidelity passes; installation approval remains on hold for two corrections.** The V2 centre-of-rotation repair works, the source is editable, and the rendered asset preserves the existing timber outhouse. There is one inherited structural omission and one measured candidate acceptance failure. Neither should be reported as an all-checks-pass result.

## Verified

- **Rotation:** builder lines 13–20 subtract the plank centre, apply the conjugated Godot-to-Blender rotation, and restore the centre. This is equivalent to the original local primitive rotation plus translation for the single-axis rotations used here. The door brace stays on the door, and roof boards slope toward the entrance; there is no remaining global-origin orbit visible in the render.
- **Entrance:** door, exposed brace, hinges, latch, vents and step are on Godot +Z (south). The original front direction and descending roof pitch are preserved.
- **Floor joint:** sleeper top is 0.14 m and floor bottom is 0.13 m, giving 10 mm overlap. Floor top and wall bottoms are both 0.21 m. Corner posts overlap the floor. No unsupported floor or wall-floor gap is introduced.
- **Roof joints within the roof assembly:** roof boards contact their edge fascia; the front edge overlaps the roof at its southern end. The missing joint is between this whole roof assembly and the walls/posts, detailed below.
- **Footprint:** all LODs fit the 2 × 2 m plot. Near bounds are X ±0.877 m, Z −0.928 to +0.970 m, Y 0–2.644 m. Medium/far remain within X ±0.877, Z −0.930 to +0.970, Y 0–2.647, below the 2.7 m height limit.
- **Editable source count:** fresh-reopen source-check passed with 73 near, 55 medium and 37 far objects, and 15 packed images. The original procedural recipe has 73 plank/hardware primitives, matching the recovered near source count. This count is read from the existing source-check, not from a second independent Blender execution.
- **Render:** SW, NE, strategy and lineup views show the enclosed timber hut, closed braced door, modest step and single pitched roof. Near board separation and hardware remain legible. Small floor/rear/door board spacing adjustments and simplified LOD board counts preserve the original assembly but are not a byte-identical geometry conversion. The shared material update is likewise not a colour-identical copy of the old custom material.
- Existing preview checks: import/capture passed; asset contract 36 checks/0 failures; candidate asset 38/0. Near/medium/far triangle counts 3212/660/444 and two surfaces each are within declared budgets. Preview installed only into its isolated copy (`installs_into_game: false`).

## Corrections

### L01 — major, inherited roof has no supporting wall/post connection

Builder lines 34–38 and 46–48 reproduce the existing dimensions at factory lines 43–48 and 56–58. At the side wall, the top is `2.34 − 0.12*z`; the pitched roof underside is approximately `2.442 − 0.121*z`, leaving about 0.10 m. The rear wall top is 2.41 m while the roof underside near z = −0.765 is about 2.534 m, leaving about 0.12 m. Corner posts stop at 2.26 m and there are no intervening rafters/top plates. The supplied elevated views largely conceal this under the eaves, but source dimensions make the gap unambiguous. Front vent gaps are intentional and should remain open.

**Small corrective implementation:** add two timber top plates beneath the roof, centred at x = ±0.68, y = 2.39, z = 0, size (0.11, 0.18, 1.62), with the same local X rotation 0.12 rad as the roof. Their lower faces overlap the side wall tops and upper faces overlap the roof underside. Extend the rear corner posts (z = −0.71) from their existing bottom 0.12 m to top 2.40 m (height 2.28, centre y = 1.26), so those plates also bear on the frame. Front posts already intersect this proposed plate. Preserve the roof silhouette, footprint, door and front louvres. Confirm joins in the resulting source/render; this is a routine structural repair, not an assertion that the old procedural geometry already had support.

### L02 — major, strict legibility gate fails

`preview-v3/legibility_test.log`: strategy asset luminance ~0.33 versus ground ~0.28; measured difference reported as **0.04**, minimum **0.10**. Five checks, one failure. The preview metrics still declare strict legibility. The hut is visually recognisable, but that subjective observation does not cancel the explicit gate.

**Correction:** adjust the local timber finish/contrast within the existing shared material convention, preserving the timber identity and hardware. Rebuild and recapture the strategy view to prove the luminance separation. Do not silently weaken the strict acceptance field. This review does not claim that the old procedural factory passes the same test; a baseline was not captured.

## Re-review required

Inspect the new roof support joins and the unchanged south entrance/footprint; read the new source-check counts (the two added plates should account for the increase at each LOD), and require a passing legibility result. Reuse existing contract checks unless the rebuilt geometry/materials require their normal candidate validation. No additional broad repository tests are indicated by this review.

Evidence root: `.asset-image/remaining-2026-11-07/latrine/`, source `build-v2`, render/report `preview-v3`. Reviewed source hash: `af88d48e41f4f7c2c5608a3414fca4b8506fd082b7367836dae36db5222382b1`; reviewed GLB hash: `da8b69977d539c6e32727e85340be90dad2afccfa3c2f4ceed322998106784a2`.
