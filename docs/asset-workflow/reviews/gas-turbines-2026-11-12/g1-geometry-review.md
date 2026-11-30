# Gas Turbine G1 — independent saved-source review

2026-11-12. Reviewer: batch_design_review. Scope: approved compact G1 Blender asset; G2 is excluded.

## Final status — v7

Ready for owner Blender review. No remaining critical or major findings in the scoped saved-source geometry/access/mechanism review. Exact final v7 source passes 832 checks at each of near/medium/far LOD (2,496 total). Both final v7 full-height front/reverse Blender renders were inspected. This is not installation approval or an operating/structural certification.

The corrected rails leave the measured 0.80 m aisle clear, all eight steps have connected seats and stringers, the filter ladder has an unobstructed side exit and supported landing, and normal controls have verified standing approaches and reaches. The new branch socket overlaps both selector shell and export pipe. The distant motor mount and fan aperture now preserve the same physical connections and clearances.

## Method

The independent audit reopens the saved `.blend`, refreshes editable collection transforms, and measures actual near/medium/far meshes. It checks a 0.50 m shoulder / 0.30 m torso envelope with 1.84 m standing height, floor support, sampled walking/climbing/side-exit transitions, control reach, 0.80 m service aisle, eight stair rises, actual shaft spans and bores, pipe/component contacts and structural supports. Obstacles include handholds, parked gates, rails, toeplates, valve handles and pipe runs. Both baseline v3 and final v5/v6/v7 full-height isometric renders were visually inspected.

The filter route climbs outside the receiving floor at X2.50/Z−2.22, side-steps west to X1.75 at Y4.40, shifts to X1.60 while still behind the door, and then approaches the north-facing door. The ground liquid-fuel selector has a genuine remote stem and an outside south stance. Access does not imply that every hot-section part can be maintained while running or without temporary equipment.

## Baseline v3 findings — corrected and verified in v4

- South walkway rail posts at Z1.29/2.11 leave 0.78 m between inner faces; the 0.08 m square toeplates intrude further. Preserve a real 0.80 m corridor by moving the runs and using narrow vertical toeplates.
- The two sixth-tread riser supports stop 7.5 mm above the stringers. Extend them to the actual supporting surfaces.
- Far LOD liquid-pump motor floats 13.4 mm above its mount because the coarse cylinder has a different lowest face. Extend its mount to contact the saved mesh.
- Far LOD oil-cooler fan blades intersect the coarse cooling-fan aperture. Retain a sufficiently round/open aperture at every LOD.
- Near LOD fuel-fitting bolts extend to X−4.005. Move those bolts inward without changing docking faces.
- The exhaust export-branch penetration needs a sealed collar around its clearance bore; the author has included this in the correction pass.

Two audit configuration problems were distinguished from model defects: the distant fitting is named `_out_body` rather than `_out_coupling`, and a final sideways step at the door unnecessarily crossed its projecting handle. The actual fitting is continuous; the corrected route approaches the door head-on. Neither required weaker collision tolerances.

Near-source supplementary joins confirmed both actual butterfly discs and their spindles, transfer case, crank, linkage and ground actuator connection. The high shaft follows Y1.90 through the independent hollow intake centrebody; the enclosed reduction presents a distinct Y1.05 output with its guard behind the docking face. Named oil paths visibly and geometrically connect tank, pumps, duplex filters, cooler, bearing supply and returns. Six separate combustor bodies and both shafts are retained at every LOD.

## Evidence

Final v7 source reports: `.asset-image/gas-turbines-2026-11-12/builds/gas_turbine_g1-v7/access-audit-{near,medium,far}.json`, each 832/832 passed. Welded branch socket contacts with both selector shell and export pipe are included. Exact artifact, source, layout and render hashes are recorded in `g1-independent-review-v7.json`.

- Source under `.asset-image/gas-turbines-2026-11-12/builds/gas_turbine_g1-v3/`.
- Independent reports `access-audit-near.json`, `access-audit-medium.json`, `access-audit-far.json` in that directory. Initial reports had 790/790/789 checks; near was subsequently expanded to test the newly authored damper linkage.
- Front/reverse views under `.asset-image/gas-turbines-2026-11-12/renders/v3/`.
- Audit script: `tools/blender/gas_turbine_access_audit.py`; layout: `gas_turbine_g1-audit-layout.json` beside this report.

The external shape reads as the approved compact turbine with six combustion cans, a tall filter intake, a separate lagged exhaust stack, a visibly stepped gearbox and distinct operator access. Final red intake/filter surfaces remain distinct from the pale hot-section insulation, silver cold core, neutral structural steel and yellow access rails. The six-can arrangement and stepped output are visible without disconnected decorative pipework. Strict v7 build/style/source-reopen checks passed in the coordinator's build report; runtime preview is tracked separately by the coordinator.

## Final finish revision

V6 changes only the scoped lagging finish to improve runtime terrain contrast. Both final v6 views were inspected: brighter neutral insulation remains distinguishable from the cold silver casing, red filter house, black supports and yellow rails; the core and exhaust contours remain readable. The exact v6 source was independently reopened and all 2,496 checks rerun successfully. V5 receipt remains as historical evidence.

V7 retains all geometry and adjusts the scoped iron finish to a lighter dark grey. Both exact final v7 views were inspected and all 2,496 saved-source checks passed again. Structure and mechanical details remain separated from white lagging, silver casing and red filter panels. The coordinator reports the full v7 Godot preview now passes. This closes the independent Blender review with zero critical or major findings; owner visual approval remains separate.
