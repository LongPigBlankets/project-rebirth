# Joining G1 independent review — v7 final visual pass

Reviewer: /root/joining_g1_review. Author is /root. Reviewed 18 November 2026.

Verdict: **ready for owner review** of the v7 Blender renders. Open visual/engineering findings: 0 critical, 0 major, 0 minor. Author reports final runtime checks passing; final runtime sheet visually inspected. Historical findings and their closure evidence follow.

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| J01 | Critical | Engineering | `tools/blender/joining_builder.py:220–222,273–274`: pressure and return use the same x2.39,z−0.88 vertical riser and share y0.42,x2.39,z−2.30..−0.88. | Separate pressure/return mains, risers and swivel seats so they are not coincident or cross-connected. |
| J02 | Major | Access | `joining_builder.py:213–214`: trigger bottom y2.42, slab y0.25; no operator platform. | Extend a connected control/linkage/pendant to adult reach, around1.3–1.5m. |
| J03 | Major | Engineering | `joining_builder.py:151,160`; `candidate_kit.py:273–287`: stationary bearing housing/cap is at the centre of its0.43m rotating wheel body. | Put supported bearings beyond the axial wheel ends and add a continuous axle. |
| J04 | Major | Load path | `joining_builder.py:186,191–194`: post ends3.675m; arm bottom3.745m and slew cap bottom3.985m. | Add a continuous kingpin/sleeve supporting arm, collar and cap. |
| J05 | Major | Load path | `joining_builder.py:227,230`: bedplate top0.57m, cylinder bottom0.63m. | Seat each plunger cylinder on a visible foot or continuous block. |
| J06 | Major | Material transfer | `joining_builder.py:281–286` and candidate area slots0/2: upper lane z0.45, width0.72; hopper centre z−0.10, opening width0.66. | Align hopper to the upper lane or add a full-width transition chute; only0.14m overlaps currently. |

Checks performed: read builder, local spec, design, candidate-kit bearing/annulus/gauge APIs and reviewer protocol; inspected approved concept. Analytically checked die heights, shell opening, roller contact distance, crane vertical support and pipe centreline coincidence. No new Blender/Godot process launched. Build v2 was observed failing the known heat-port front-clearance check; author is fixing it.

Keep: genuine open-ended shell, C-frame internal dolly, separate accumulator/forge, exposed iron rollers and the detailed early-industrial tooling. Concept scope and8×6m footprint remain intact. Do not interpret this review as animation or pressure-system certification.

## v3 render pass and subsequent source inspection

Inspected `.asset-image/joining-2026-11-18/renders/g1-v3/joining_g1-{front,reverse,mechanism,top}.png`. Source was already changing, so these are not renders of the following repairs.

- J02–J06 have source corrections: reachable pendant, external roller bearings with axle/crossbar, continuous kingpin/sleeve, cylinder seats, and hopper moved to z+0.45. Final rebuilt geometry still needs verification.
- J01 is **not yet fixed** by offsetting return to x2.11: at y0.42 it still crosses the supply header at z−2.30 and crosses the supply west branch at x−2.52,z−0.65. Route the return on a separate elevation, with explicit clearance and supports.
- J07 **major, load path:** the flywheel guard is a floating orange half-ring in front/mechanism renders (`joining_builder.py`, `Flywheel_UpperGuard`). Add anchored brackets from both ends to the pump frame without intersecting the rim.
- J08 **major, concept fidelity:** broad shell/frame/accumulator faces are visually flat charcoal against near-white paving. In the mechanism render, shell fasteners read as bright faceted studs rather than wrought/riveted plate. Improve broad-surface roughness/value separation and use rounded, appropriately dark rivet heads, keeping G1 conveyors and structural iron unpainted. Author already plans a scoped worked-plate finish.

v3 build evidence: source reopening passed (1,405/786/680 editable objects); strict material/coverage checks have no reported problems. Godot runtime/legibility evidence still pending. No full animation test is implied.

## v5 re-review

Inspected all four `renders/g1-v5/joining_g1-{front,reverse,mechanism,top}.png` images and current source. Verdict remains **revise**, for J09 below; J01–J08 are resolved for owner visual review.

| ID | Status | Evidence |
|---|---|---|
| J01 | Fixed | Return main at y0.53, supply y0.42; crossing pipe radii0.028+0.035 leave0.047m surface separation. Opposite-side risers and separate seats. |
| J02 | Fixed | Connected pendant at y1.52, visible beside shell in front/mechanism. |
| J03 | Fixed | External bearings, crossbars and continuous axles visible in mechanism/front. |
| J04 | Fixed | Kingpin and sleeve now bridge post and arm. |
| J05 | Fixed | Cylinder seats connect plunger bodies to bedplate. |
| J06 | Fixed | Hopper aligned z0.45 with feed lane; top view verifies position. |
| J07 | Fixed | Two guard brackets anchored outside the rim, visible front. |
| J08 | Fixed for visual review | Lighter wrought shell, rounded dark circumferential rivets and bevelled C-frame improve large-form reading. Result remains a stylised game asset, not the photographic concept's weathering/detail density; owner judges appearance. |

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| J09 | Major | Load path | v5 mechanism image, chain above C-frame; `joining_builder.py:193–197`. Alternating links use fixed X/Z normals at about0.06–0.067m pitch. On the right leg Δx≈0.062m exceeds the adjacent rings' combined x reach0.007+0.036m, leaving about0.019m air gap. | Orient links relative to the chain tangent and overlap their apertures correctly; alternate planes around the tangent. Join ends with visible eyes/shackles to the C-frame and block. |

No remaining opposed-die, shell clearance, pump seating or pipe crossing defect found in this pose. Runtime checks remain author's responsibility; this review does not certify a production cycle.

## v6 final visual pass

Inspected `renders/g1-v6/joining_g1-front.png`, `joining_g1-reverse.png`, `joining_g1-mechanism.png` and `joining_g1-top.png`, plus the revised source `chain()` and lifting eyes. J09 is **fixed**: elliptical links align to each leg's load tangent, alternate planes, and use at most0.060m pitch with0.052m outer half-length; the visible chain passes continuously between forged frame eyes and block shackle in the mechanism view. J01–J08 remain fixed; no regression found.

Scoped matte grey castings distinguish the accumulator, riveter and duct from the shell/black conveyor rollers. The result preserves the concept's complete equipment layout and detailed process story; simplified wear, edge treatment and small tooling remain a deliberate game-art abstraction. Appearance is ready for the owner to judge.

Read v6 source-check and metrics after the image pass. Fresh source reopening, strict style and material coverage pass. Runtime terrain contrast is pending at review time, so this is approval to show the candidate, not to install it or claim all runtime gates pass. Author reported v5b runtime tests303/36/13 passing but terrain contrast0.03; these are not v6 evidence.

Keep the hollow shell and opposed internal/external dies, connected two-point suspension, separated hydraulic circuits, reachable pendant, raw-black iron conveyors and period tooling. No Blender/Godot process was launched by this reviewer; review stayed read-only except this file.

## v7 confirmation

Inspected all four `renders/g1-v7/joining_g1-{front,reverse,mechanism,top}.png` views and `runtime-g1-v7/review-sheet.png`. The material-only brightening preserves grey cast iron and a darker shell against raw-black conveyors/tooling, without introducing a stainless or brightly painted appearance. No visible geometry or connection regression; J01–J09 remain fixed. At strategy scale the accumulator, shell, hearth and overhead jib remain individually legible.

Author reports unchanged v6 geometry, JoiningPlate multiplier2.8→4.0 and cast-iron5.0→7.0, runtime checks36+317+6+13 passing, and strategy luminance0.41 against ground0.31. These numeric results are author-supplied, not independently rerun by this reviewer. The final runtime sheet supports the visual legibility conclusion. Ready for owner approval, with no open findings; installation still depends on that approval.
