# G4 person-traversal access review — 8 November 2026

## Final access-v3 verdict: ready for owner visual review

**The replacement has a coherent, unobstructed modeled route from ground to the door floor, gallery and roof. All five baseline access findings below are resolved in access-v3.** I independently inspected all six person-scale review images, the current G4 access source, the audit implementation and its results. The 117 person-envelope/geometry checks pass. The separate full asset preview passes 861 checks (36 contract, 764 candidate, 23 legibility, 38 grade-ladder); G3→G4 silhouette difference is 25%. Those ordinary asset checks are supplementary evidence, not the reason for the access verdict.

Exact reviewed source: `.asset-image/remaining-2026-11-07/filters/g4-access-2026-11-08-v3/particulate_filter_g4.blend`, SHA-256 `e66d4a5f6940fee071cd4d92fa4bcf4c3256740589401013ec50f6d1c732a890`. Runtime GLB SHA-256 `5b4c1a627eeae4a57155a0e9959b0f560e9915d1cf6f27116716c4cfea711a85`. Preview: `g4-access-preview-2026-11-08-v3/preview-report.json`. This is a review of the candidate, not an installation or owner approval receipt.

The earlier engineering report is retained unchanged at SHA-256 `03f99e20c764f08865e10282f6f174e3853ba243350378603008626f38723ddb`. Its access conclusion is superseded by this report; the baseline failures are preserved below rather than erased.

## Exact final traversal

Coordinates use X east, Y height and Z south. Floor heights denote feet. All three flights are through-exits, not an assumed side-step around a rail.

| Stage | Climb and exit | Supported walk to next stage |
| --- | --- | --- |
| Ground → doors, 4.12 m | Face west at rung plane X=2.75, Z=2.50. First rung centre Y=0.28 is reachable from terrain; ladder feet sit completely on the 0.10 m entry pad in the foundation notch. Climb outside the floor, then step west across the 0.22 m rung-to-edge gap at X=2.53. | Stand at (2.18,4.12,2.50), turn north, then reach (2.25,4.12,2.32). The door floor spans X[-2.28,2.53], Z[1.55,2.88], so this is also a working floor leading west to the doors. Gate 1 parks against the south edge Z=2.88, clear of the turn. |
| Doors → gallery, 6.70 m | Face north at X=2.25, rung plane Z=2.10. The approach stands on the door floor. Climb outside the gallery south edge Z=1.90, then cross its 0.20 m gap and stand at (2.25,6.70,1.70). | Move east to (2.44,6.70,1.70), then north to (2.44,6.70,1.10). This deliberate jog passes east of the short ladder and its flared handholds. Turn west and approach at (2.32,6.70,1.10). The gallery extends to X=2.78. Gate 2 parks to the west of this path. |
| Gallery → roof, 7.82 m | Face west at rung plane X=2.10, Z=1.10. Climb outside roof edge X=1.88, cross the 0.22 m gap, and stand at (1.55,7.82,1.10). | Continue west along the south roof aisle toward (0.40,7.82,1.10). Gate 3 parks along Z=0.72, north of the walking body. The south guard at Z=1.42 and rapper row at Z=0.65 leave the inspected aisle clear. |

The redundant north 3.42 m floor and its dependent access flights are removed from G4's generated route. No ladder now passes through a receiving slab. Rungs stop below their destination floors (highest rung tops 3.935, 6.375 and 7.555 m); upper stiles flare to approximately 0.705 m clear width and handholds continue 1.10 m above the floor. Each flight has six stand-offs onto support posts and near-LOD bolted brackets. Ground foot plates are fully supported by the low pad. Standing shoe locations in the reviewed dismount/turn poses lie on their respective floor bounds; the 0.20/0.22 m transfer gaps are deliberate step-across transitions, not standing floor.

## Final evidence and limits

The six images in `g4-access-2026-11-08-v3/access-review/` show ground entry, middle dismount, the next flight's foot, gallery dismount, roof dismount and the overall route. The orange people are review-only and absent from both saved editable source and runtime GLB. I viewed every image; captions and direction arrows agree with the final coordinates above.

`tools/blender/particulate_filter_access_review.py` checks the actual editable meshes using AABB broad phase, triangle BVH intersection and containment, rather than ignoring inconvenient objects. All exterior gates, rails, stiles, flares, rungs, brackets, equipment and ducts remain obstacles. It samples three ascents, three step-offs and five inter-flight walking segments, plus two conservative 0.58 m square turning envelopes. The earlier long-conduit AABB false positive is resolved by actual triangle testing; the failed first gallery-jog pose was corrected to the final coordinates, not waived. The inspected roof aisle pose also passes actual-mesh testing.

This is a bounded visual/mechanical plausibility review of the stated 1.75 m person envelope, open service gates and modeled floor route. It does not certify occupational standards, fall protection, gate dynamics, structural capacity, a full articulated climbing animation, or access for every body size. No unresolved substantive obstruction was found along the specified route. Owner visual approval remains separate.

## Baseline verdict: revise

**The engineering-v7 access arrangement is not traversable as previously claimed. Five major findings remain in that baseline.** This review supersedes the access portion of `filter-g4-engineering-2026-11-08.md`; that earlier file is retained unchanged. Joined ladders/platforms and passing asset checks did not prove that a person could climb, dismount and reach the next flight.

Baseline GLB: `ca729c2600006d1484a85d17744f9397ea9a4cd9a31ea8de8641f16142e4074a`, from `.asset-image/remaining-2026-11-07/filters/g4-engineering-2026-11-08-v7`. Evidence includes that source's G4 access calls, generic `candidate_kit.py` ladder/platform/rail implementations and full SW/NE/top views. G1–G3 are excluded from changes.

## Person envelope and method

Use a 1.75 m person, 0.50 m shoulder width and 0.30 m torso depth for this visual audit. Rotate the box with the person's facing direction; check feet on actual floor/rungs separately. Include head, shoulders, hands at exit, and the transition from climbing to standing. These are explicit review dimensions, not certification against a building or occupational standard.

For each flight, verify: supported approach stance; toe space behind rungs; climbing torso outside the receiving deck; no floor over the climber's head; final foot transfer; open passage between handholds; guard/kick-plate interruption; room to turn and approach the next flight. Count parked-open gates, flared upper stiles, brackets and neighboring ladders as real obstacles. A through-exit and a side-step exit are different designs; do not assume one can substitute for the other.

## Every v7 flight and connecting walk

| ID | Baseline stage | Person-level failure and exact evidence | Required correction |
| --- | --- | --- | --- |
| A01, major | Ground → north 3.42 m | `GroundAccessLadder` is at x=-2.12,z=-1.73, **inside** the solid receiving deck x[-2.38,2.38], z[-1.86,-1.43]. A north-side climber faces south; the head/torso crosses the deck underside before the feet reach it. Generic rungs also continue above the landing: `ladder()` generates rungs to y1+0.9, not only below the floor. | Remove this redundant flight/deck in the connected replacement route, or provide a real outside-edge/hatch arrangement. Never put the ladder centreline through a solid slab. |
| A02, major | Ground → south door deck 4.12 m | `DoorAccessLadder` x=2.04,z=2.05 ends at the deck edge, but generic rungs persist above it to about y=4.88: bars at ankle/knee/hip height obstruct a through-dismount. A side-step is not supplied: east deck ends at x=2.28, only about 0.03 m beyond the stile; the west side meets the guard. | Use a deliberate open-top through-exit, with rungs ending below the floor, flared handholds, an actual matching guard opening and a standing landing. Make this door deck the first stop on the route upward. |
| A03, major | North/south working decks and connection | North platform depth is only 0.43 m and partly intrudes into the casing north face z=-1.50; its continuous kick plate occupies the outer edge. The door deck is only 0.65 m deep, with doors/sight fittings projecting beyond the casing. Neither supports the assumed ordinary walking envelope. The door deck is disconnected from the north-based route to the gallery. | Provide a wider south door working floor and a single onward route. Remove the north access-only remnant. Do not join them with an east walkway at y=4.12: the corrected gas nozzle at y=5.20 would cut across the person's torso/head. |
| A04, major | North 3.42 → east gallery 6.70 m | The upper flight has an open exit, but its approach pad is only x[1.90,2.43],z[-2.20,-1.70]. The rung plane z=-2.05 leaves only 0.15 m of pad north of the ladder, insufficient for the stated standing approach depth. Reaching it also depends on failed A01/A03. | Supply a full approach stance on the widened door landing, then climb directly to the gallery on a separately positioned flight. Prove the gallery dismount before turning toward the next ladder. |
| A05, major | East gallery 6.70 → roof 7.82 m | The short ladder is at z=2.05, facing north, while the gallery floor ends at z=2.18. The guard opening added in v7 does not create the missing floor for a climber standing south of the rungs: only 0.13 m remains behind them. Opening the guard alone was insufficient. | Reorient the short flight westward from a properly sized east gallery into the south roof aisle. Check a real approach, climb and dismount plus a bypass behind it; keep an opening in the upper east guard. |

## Coordinated replacement route, before modeling

The builder and reviewer agreed the route should be **ground → south door floor at 4.12 → east gallery at 6.70 → south roof aisle at 7.82**. Remove the old north 3.42 m access level and its dependent ladder. No distinct serviced equipment requires that intermediate floor. Preserve corrected gas/HV/plate routes and the exact external ports.

1. **First flight faces west.** Outside the door floor's east edge, with the receiving floor behind it and a clear through-opening. Proposed rung plane X=2.75 with receiving edge X=2.53. Provide a local ground-entry notch/low footing so the first rung is reachable from terrain; do not assume a person standing east of the slab is already at slab height 0.40. A final toe/footing check is mandatory.
2. **Door floor is a working landing.** Widen southward from z=1.55 to at least 2.70; keep a clear path across both door positions. The first flight dismount must not strike the next flight's stile or a parked-open gate. Gate 1 should park along the south boundary rather than across the next ladder's approach.
3. **Second flight faces north.** At x=2.25, proposed rung plane Z=2.10, landing on the gallery's south edge Z=1.90, preserving 0.20 m step-across. This updates the earlier 2.00/1.80 sketch after allowing for the third flight's flared handholds.
4. **Gallery is a true transfer floor.** Outer edge X=2.78 provides bypass width east of the short roof ladder. The person steps off flight 2, makes a deliberate eastward jog, then moves north before turning west to flight 3. Walking directly north from the dismount can hit the third ladder's stile/head-height flare; this must be checked as a continuous path.
5. **Third flight faces west.** Rung plane X=2.10, z=1.10, with receiving roof edge X=1.88. Enter the clear south roof aisle through an east-guard opening, with enough handhold and torso clearance. The gallery must retain room behind the ladder for the approach and transfer path.

Use approximately 0.55 m rung width and 0.75 m flared through-exit openings, with handholds continuing about 1.0 m above each destination floor. No cross-rung, kick plate or closed guard may obstruct the exit. Gate-open geometry must be included in the validation, with its parked position clear of both walking and climbing envelopes. Stiles require visible brackets/stand-offs onto real support members; do not replace toe space with a rail embedded in the wall.

These coordinates are a coordinated draft, **not a pass**. Actual-mesh person checks determine the final values. In particular, shifting flight 2 south to clear the upper flare can make its stile collide with flight 1's dismount: check all flights together. If necessary shift the first flight/dismount south slightly and extend only the relevant door-floor/parked-gate boundary, remaining within the module envelope.

## Required review captures and checks

- Include unexported 1.75 m person proxies at ground approach, each climb below/through the landing, each dismount, each turn and each next-flight approach; label stages and direction arrows.
- Test the walk segments between those poses, not only isolated boxes. For a turn use the swept torso envelope or intermediate orientations. Do not ignore the head-height flared stiles of another flight.
- Check actual floor coverage for both shoes, not just the person centre. Record any foot transfer across the ladder-to-platform gap separately from standing poses.
- Include all rail posts, kick plates, stiles, rung tops, braces, equipment, ducts and open gates. Conservative AABB checks may flag false positives, but each must be resolved geometrically rather than blanket-ignored.
- Show route/section captures from east and south as well as SW/NE/top; confirm no required ladder passes through an uncut floor. Only then run ordinary asset/legibility/full-ladder checks. Those checks alone are not access evidence.

## Reference basis

[Cotterman fixed ladders](https://www.cotterman.com/products/fixed-ladders/) distinguishes walk-through handrails from side-step/hatch arrangements and shows separate mounting stand-offs and landing gates. That supports modeling the actual exit type rather than treating an upright ladder as sufficient. [HYMER fixed-ladder components](https://www.hymer-steigtechnik.de/en/products/fixed-ladders/individual-parts) is an additional component reference. This review does not claim compliance with the manufacturers' standards or ratings.

## Checks performed

Re-read all four v7 flights and both connecting-deck branches from source; inspected generic rung extension and deck/guard dimensions; compared standing/climbing envelopes to those bounds; coordinated a connected replacement route before geometry changes. Subsequently reviewed the exact access-v3 evidence and source as documented above. No shared builder/spec/brief edit or new build was performed by this reviewer.
