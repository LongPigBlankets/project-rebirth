# Why the Sol asset runs struggled

The strongest explanation in these records is **weak enforcement of relationships between parts, combined with expensive late repair loops**. The agents could list the machinery, emit editable Blender/GLB assets, and satisfy many formal constraints. They were less reliable at ensuring that shafts, guards, moving fixtures, support structures and material routes worked together as one assembly. This is an observation about these runs, not proof of a general model limitation.

The direct, grade-by-grade process produced the G1–G3 models the owner approved. It also benefited from prior failures, reviewed images, resolved brief contradictions, more geometry, and repeated owner feedback. We cannot attribute the entire improvement to Astra or compare token efficiency from the available records.

## What was actually tried

| Run | Assignment | Outcome relevant to this review |
|---|---|---|
| Original pilot | Three Sol Extra High workers; one complete ladder each: gas storage, machine tools, particulate filters | All three ladders requested changes in the independent review. Machine tooling passed every formal assertion despite confirmed rest-pose collisions. |
| Machine-tool Dream trial | One Sol High builder and one separate Sol High reviewer; four generated targets; all four grades | The reviewer caught substantial defects. Final G1 passed the sampled physical gate; G2 failed visual/progression checks; G3 retained grinder collisions; G4 failed accent coverage. The family remained held. |
| Direct continuation | Primary assistant, one grade at a time, using the existing generated references and owner feedback | G1, G2 and G3 reached owner approval. No independent agent reviewed these direct builds. Internal G3 auger geometry and working animation remain explicitly incomplete. |

Sources: [original independent review](</Users/crisu/Documents/ChatGPT/Project Rebirth/pilot-independent-review-2026-09-19/REVIEW.md>), [Dream trial assignment](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/TRIAL.md>), [Dream final review](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/review/FINAL_REVIEW.md>). The companion [evidence record](evidence.json) identifies and hashes the inspected files.

## Where the geometry failed

**Parts were present but their relationships were wrong.** In the original machine G1, 34 of 40 chuck vertices were inside the headstock; all drill spindle and chuck vertices were inside the support column. The G4 robot intersected its CNC door. Gas G1's crown ladder crossed the bell; gas G2 had floating landings, unsupported standards and a disconnected lightning finial. Filter G3/G4 hopper outlets stopped short of collection hardware, while maintenance ladders started on elevated platforms without a ground route. Component names and external port markers did not establish physical continuity.

**Rest-pose fixes did not reliably solve the whole travel envelope.** In the Dream G2 rough gate, the arbor crossed solid supports, table-mounted dividing fixtures hit the cutter at travel endpoints, the shaper hit its vice, and the crane's hand chain hit the shaper at its pickup angle. G3 initially had both grinder tables/chucks intersecting wheels, guards or machine bodies. Its final export still had cylindrical headstock/tailstock crossings at opposite endpoints and surface-workpiece crossings with the column/casing/guard. A distinct workpiece was essential: intended cutting contact could not excuse collisions with the fixture or casting.

**Process routes were treated too locally.** The Dream G2 initially omitted both coolant returns and a mill-to-swarf transfer. G4 had separate gaps after the coolant pump, briquetter, EDM residue press and metrology station. These were not missing decorative details; they broke supply, return or product paths. The original filter's comment that hoppers converged did not correspond to modeled convergence. See the [G2 rough gate](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/review/reviewer-g2-rough-gate.md>) and [G4 rough gate](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/review/reviewer-g4-rough-gate.md>).

**Visual progression and composition were resolved late.** Dream G2 was physically repaired but still had only 15% silhouette change from G1 against 20%, and 1.4% strategy accent coverage against 2%. Original filter G3→G4 measured 10% against 20%. Small accessories could not fix a major massing problem. G4's supposed guard frames were initially large solid panels hiding the robot; replacing them with real perimeter rails exposed the glazing and triggered a different coverage failure. A high-level visual review needed to happen before detailed machining accessories and services.

## Inputs and tooling also contributed

The briefs were detailed but not internally solved layouts. Recorded coordinator decisions corrected a 2.2 m jib that could not reach its assigned stations, a 1.8 m robot expected to service a location 2.86 m away, a low swarf tray expected to reach a higher outlet without a lift, and an LED strip longer than the available mast tip. The agents correctly escalated some of these. The coordinator supplied feasible interpretations; those corrections should have been part of the worker packet from the start. [Engineering dispositions](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/review/coordinator-dispositions.md>).

Generic checks covered bounds, ports, materials, budgets and named groups. These assets were declared articulated, so generic animation checks did not test actual motion. That scope was intentional, but it left assembly collisions to bespoke review. The original machine ladder passed all formal assertions while defective. Surface intersections also miss complete containment; vertex-only checks can miss crossing beams. Both were necessary in the independent audit. A passing formal report was being asked to prove more than it measured.

Some measurements were misleading. Tall gas/filter assets were cropped by footprint-based close cameras, causing false zero-paint measurements. Buried gasholder pieces were allowed by the builder but rejected after static joining changed their imported names. Handoff maps still selected older `final` builds while reviewed geometry lived in `review5`. These are pipeline defects, not evidence that Sol could not model the requested shape. They also encouraged repairs to the wrong target.

Material rules created coupled constraints. The Dream G3 repeatedly failed coverage, then achieved coverage partly by painting lower structures contrary to the brief. G4's proper open guard increased visible glass, classified as accent, to 20.3% against 12%. The builder needed both placement rules and an early rendered coverage check; assigning a permitted token was insufficient. Failures close to a threshold were sometimes patched without margin, causing another expensive round trip.

## Why the two-agent loop did not finish cleanly

The reviewer was valuable: its mesh audits identified exact moving/static pairs, absent support paths and interrupted transfers, and it retained honest held verdicts. The problem was not simply that both agents agreed with each other. However, the feedback arrived after substantial geometry existed, and local repairs often exposed another coupled defect. A family-wide builder also required final rebuilds after shared source changes, multiplying tool work across four grades.

The coordinator shares responsibility. The intended retry cap was repeatedly exceeded. The event log explicitly records G3's `rough-01` through `rough-01f` material/coverage sequence, additional G2/G4 repairs and a later final visual repair. Continuing small patches without first resolving the whole affected assembly used more iterations and weakened the stopping rule. The final G3 GLB was identical to the failed rough-04 GLB; another export had not repaired those known physical defects. [Coordinator events](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-dream-trial/usage/coordinator-events.jsonl>).

The Dream targets helped establish recognizable machines and visual direction. They did not solve 3D clearance, hidden supports, power transmission or material flow. The direct builds reused the same references successfully, so the evidence does not support blaming image guidance itself. The useful role for a reference is composition and proportions, followed by independent geometry checks.

## What the cost evidence can and cannot say

| Dream grade | Saved build directories | With successful completion report |
|---|---:|---:|
| G1 | 5 | 4 |
| G2 | 7 | 5 |
| G3 | 11 | 5 |
| G4 | 7 | 3 |
| Total | 30 | 17 |

Directories include rough builds, repairs and frozen verification; they are not 30 independent design attempts or provider requests. Thirteen lack a successful completion report. A successful build still says nothing about later physical approval. The builder/reviewer assignment-to-completion timestamps span about 90 minutes, including tool execution and waiting.

The direct G1/G2/G3 ledgers record **8/13/9 builds before visual approval**, with **3/6/3 failed build gates**. G3's additional provenance-only promotion rebuild is excluded; its GLB is byte-identical to approved g3-09. These are not matched experiments: the direct run omitted G4, inherited prior learning, and included multiple owner-driven design changes. It also spent more geometry: the final direct G3 is 27,914 near triangles versus the Dream G3's 13,742, while recorded draw increments were 120 versus 110. Better detail was not free.

Agent and image provider token counts are unavailable in the inspected records. Null usage is not zero. We cannot honestly claim Astra was cheaper, quantify supervisor overhead, conclude that Sol High is worse than Extra High from this comparison, or predict Luna efficiency. Completed, owner-accepted assets per total measured cost would be the useful denominator in a future comparison—not first-build speed or nominal token price.

## A better next Sol assignment

1. **Approve one grade's arrangement first.** Supply the scoped JSON, resolved engineering decisions, one reference, an annotated layout with machine axes, and the intended moving envelopes. Approve the large masses and grade difference at strategy scale before detail.
2. **Give the builder a physically bounded assembly.** For example: the grinder with bored supports, guard, mounted workpiece and full table travel. Require a rough render and saved-mesh checks before adding the washer, extraction and cabinets. Keep one owner for the module layout.
3. **Make the reviewer test relationships early.** List exact pairs that must clear, exact intentional process contacts, ground-to-equipment support paths, and source-to-destination material routes. Check rest pose, intermediate poses and endpoints; include containment checks and all LODs where relevant. Bind findings to an artifact hash.
4. **Run cheap checks before expensive captures.** Validate dimensions and local clearances, then a small fixed-camera render and coverage estimate, then the full Blender/GLB/Godot gate. Check silhouette and material placement early enough to change the main geometry economically.
5. **Escalate after two failed repairs of the same assembly.** The supervisor should reconsider its layout or brief interpretation before allowing another bounded attempt. Do not keep adding detail around an unresolved mechanism. The supervisor owns instruction conflicts and shared-tool defects.
6. **Freeze one accepted grade and expose only necessary dependencies.** Keep the shared kit fixed; separate grade-specific implementation where practical so unrelated edits do not invalidate every rung. Handoffs must identify the latest complete source, exact GLB, reports and held conditions. Record builder, reviewer, supervisor and child usage separately when telemetry is available.

I would keep the independent Sol reviewer. The next experiment should narrow the builder's scope and strengthen these intermediate gates before changing its reasoning effort or switching to Luna. That recommendation follows the observed repair pattern; it is not a measured model ranking. The supervisor can spend its attention on layout, contradictory requirements and final visual judgment, while Sol handles bounded construction and reproducible checks.
