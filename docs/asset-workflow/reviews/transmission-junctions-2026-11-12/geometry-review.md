# Transmission junctions — independent geometry review

Final verdict: **ready for integration — no unresolved major engineering/access findings in the six exact v5 sources**. All **1,323 independent saved-source checks pass**, both final Blender views for every variant have been visually inspected, and both raised-deck case-clearance probes pass. The owner's approved six concepts are preserved, including platform-free G3 corner and corrected four-arm cross topology. Parent reports the strict v5 runtime preview also passes all gates. Installation receipts remain separate.

## Final v5 evidence

| Variant | Saved-source checks | Result |
|---|---:|---|
| G2 corner | 122 | Pass |
| G2 tee | 154 | Pass |
| G2 cross | 186 | Pass |
| G3 corner | 189 | Pass |
| G3 tee | 315 | Pass |
| G3 cross | 357 | Pass |

Exact files are `.asset-image/transmission-junctions-2026-11-12/builds/<id>-v5/<id>.blend` and the adjacent `access-audit.json`. The 12 inspected views are `renders/v5/<id>/<id>-iso.png` and `-reverse-iso.png`. `independent-review-v5.json` binds source, audit, layout and render hashes to this verdict. Builder SHA256: `ba61173c1b0e19b015b3f3831583047e2708e6d585c8da1e2f211181c4a522fb`.

All three baseline findings below are **fixed**: pump feet contact their bodies, vent uprights contact grounded feet, and vent pipes pass through actual bounded guard apertures and attached annular glands. Exact pipe/guard and pipe/gland BVH checks pass. Fixed red rings are present and correctly located at all three editable LODs. The wider G2 cross and G3 corner cases retain clear body routes and reachable controls. Both tee and cross retain an actual .80 m clear deck aisle, supported tread transitions, unobstructed entry and continuous supported handrails. Final casing-to-deck/rail clearance is at least .12021 m for tee and .06364 m for cross.

One layout-only correction follows the larger G3 corner case: the independently tested .80 m aisle rectangle now ends at Z−1.10 rather than Z−1.00. This remains beyond the unchanged operator's shoulder envelope (stance Z−1.40, shoulder edge Z−1.15) and excludes unused space beside the enlarged drain manifold. Every approach, actual standing body, foot and service reach pose is unchanged; no physical-clearance threshold was relaxed. Final front/reverse views show complete beacon caps with frame margin and coherent arm/access layouts.


The final v4 finish revision divides the G3 casing faces at Y1.00 into a dark lower body and satin upper body without moving the outer surface. Both final Blender views of all six v4 assets were inspected: the silver upper hub and sleeve/four red rings preserve the approved G3 distinction, while the service routes and full beacon framing remain clear. All 1,323 saved-source checks and both casing/deck probes were rerun on v4 and passed; this is not an assumed carry-forward from v3. Earlier version evidence remains preserved.

The final v5 family-local satin token changes neutral linear albedo to .55 while preserving metallicity and roughness. All six G3 v5 views were inspected: the shaded SW finish is subdued silver, while NE highlights read clearly as satin silver; the silver upper casing/sleeve and four red rings retain the approved distinction. G2 v5 corner/cross front views were inspected directly; the other four G2 images are pixel-identical to the already inspected v4 views (RGBA comparison). All six exact v5 sources again pass 1,323 checks, and both v5 casing/deck probes pass. Parent reports final v5 runtime preview all-pass, including 70 ladder, 1,087 candidate and 37 legibility checks. No further review changes are required.

## Evidence and scope

Reviewed the six authoritative briefs and approved concept directions, completed builder source, actual editable meshes from all six `builds/<id>-v2/<id>.blend` sources, and both the G2 v1/G3 v2 front and reverse renders for every shape. These baseline views are retained for comparison; the final paired v4 views listed above have also been inspected. Source/render evidence lives under `.asset-image/transmission-junctions-2026-11-12/`.

The independent audit is `tools/blender/transmission_junction_access_audit.py`, frozen SHA256 `5c092d0194e2bc0ef5118048f1a8abadfe6dadba012ff299290cf5af3e3af896`. Six adjacent `*-audit-layout.json` files specify the reviewed route and concrete part selectors. The audit reopens the saved source and measures actual triangle meshes. It tests 1.84 m standing bodies with .50 m shoulders/.30 m depth, supported soles, discrete stair transfers, an unobstructed .80 m aisle, reachable actual service handles, radial shaft/port alignment and continuity, hollow bearing bores, guard clearance, support contacts, and four correctly colored fixed rings in every G3 LOD. This is a game-asset rest-pose review, not structural, throughput, operating machinery, or regulatory certification.

An audit-only issue was corrected before final rebuilds: Blender does not update hidden editable LOD world matrices until their collections are evaluated; all editable collections are now temporarily exposed and updated in memory before measurement. Exact-name selectors distinguish each vent pipe from similarly prefixed support meshes. Neither change alters model geometry or acceptance thresholds.

## V2 baseline findings — all fixed in v3

| Finding | Saved evidence | Required correction |
|---|---|---|
| Shared scavenge pump floats above mounting foot | Actual body bottom .095 m, foot top .09 m; nearest triangle gap .005 m in all six sources | Extend foot to contact body, preserving the pump's circuit position |
| G3 vent uprights lack a structural support | Each arm has upright-to-structural-support gaps .113 m and .1635 m | Extend/support uprights to grounded feet or an actual skid-mounted bracket |
| G3 bearing vent crosses closed guard sheet | BVH intersections between each exact `Arm_<side>_Vent` and `Arm_<side>_Guard_Terminal_crown_1`; local radial X2.50, transverse Z.06, crossing at approximately Y1.354 | Provide a bounded real penetration/gland through the crown, retaining surrounding guarding |

G2 corner/tee/cross v2 audits contain 122/154/186 checks, with only the mounting gap failing. G3 corner/tee/cross contain 183/306/345 checks, with 5/7/9 failures respectively, all in the three categories above. All body/foot/control/stair checks passed. Four G3 rings exist, retain their red power-paint material, and occupy the correct west sleeve positions in near/medium/far editable sources.

The separate `case-deck-clearance.py` probe measured G3 cross casing/closure/bolt/mount-foot to actual deck/railing meshes. Minimum clearance is .06364 m at the NE mounting foot to railpost seat; main housing clearance is .09192 m. The reviewed .05 m minimum is satisfied; `case-deck-clearance.json` records all parts.

## Design and visual consistency

The modeled corner/tee/cross have exactly W/S, W/E/S, and W/E/N/S arms respectively. The cross corrects the ambiguous three-arm concept view. Branch cores stop inside the enclosed casing; their supported, coaxial exterior shaft lines continue into the real docking half couplings. The G2 oil circuit has a low hand-transfer fill pump and a high reservoir, plus an explicit scavenge stage for uphill returns. G3 uses a separate service unit, low pressure-feed/return routes and an elevated bearing-vent circuit.

G3 corner retains ground-level controls and has no deck, stair, or beacon mast. G3 tee/cross use the empty NE quadrant for their .45 m service deck and three equal .15 m steps, avoiding crossing branch shafts. The controls face the operator on the deck; the rail, actual handles and reachable stance were measured together. Rendered silhouettes and palettes retain G2 dark iron/red/brass and G3 silver/red distinctions. Parent owns the strict runtime ladder, material-coverage and growth checks; this report does not substitute for those checks.
