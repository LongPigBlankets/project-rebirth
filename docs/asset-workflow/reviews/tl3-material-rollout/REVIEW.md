# TL3+ material rollout review

G4 g4-10 is approved by the owner. Its exact Blender and GLB hashes are recorded in `../../approval.json`. Approval covers the reviewed appearance and articulated geometry; working production animation remains outside that acceptance. It remains staged, not newly installed by this review.

**Recommendation: adopt the finish system, with component-specific assignments and progressively cleaner paint. Start with the approved Machine Tool G2/G3, then installed process chambers and burner exteriors.** Do not replace every grey material with chrome or force all four metals into every asset.

## Scope and evidence

Read-only review of candidate contracts, source builders, factory material overrides, exported GLB material descriptors and saved metrics. Located 37 TL3+ GLBs (including G4), with 10 installed on the G4 branch. Five additional gasholder/filter rungs have historical review imagery, but their original pilot worktrees are absent. The inventory includes built candidates whose approval has not been established; “built” is not “accepted”. The earlier machine-tool dream candidates are superseded by the approved direct builds.

Visually inspected the historical gas/filter ladder and existing Godot assembly, process-chamber and burner lineups, alongside the current machine-tool renders. Those older images document their original lighting, not a fresh test under the new environment. The remaining families received source/material inspection, not new visual sign-off. Legacy models without explicit TL metadata were not assigned guessed technology levels. `inventory.json` records all 42 entries, chosen paths, GLB hashes, materials and surface budgets. Inferred finish assignments below are proposals.

## What should carry across

- Satin steel: broad structural and service metal; opaque with soft highlights.
- Dark alloy: cast machinery, bearing housings, drives and selected heat-resistant assemblies; subtle grain. This is a visual finish, not a claim that every dark part is titanium.
- Polished metal: exposed shafts, slideways, rollers, rods, tools and selected clean ducting. Use it as a limited highlight.
- Rough grey sheet: cabinets, access panels and appropriate sheet enclosures. Existing painted cabinets should remain a coating, not become bare metal merely because they are grey; use a low-metallic coating variant where appropriate.
- Clean enamel: maintained painted shells, tinted to their actual industry. Manufacturing stays orange; metallurgy, chemistry and power keep their own palette. Do not recolour all families orange.

TL3 should retain localized wear around access and work surfaces, with cleaner enamel and small polished working areas. TL4 can use more consistent coatings and finer grain. TL5 can be cleaner and more precise, while process dirt remains where the machinery creates it. Soot, refractory, rubber, copper, brass, glass, abrasive wheels, insulation, port colours and safety markings retain their own materials.

## Proposed assignments by family

| Family and technology | Recommended treatment | Constraint / rollout decision |
|---|---|---|
| Machine Tool G2 · TL3 | Clean orange guards; satin columns and bed hardware; dark cast mill/shaper and gantry hardware; polish slideways, spindle, rollers and the large sliding bar; rough cabinet panels. | Approved direct build, 19/24 surfaces. First trial. Preserve its worn-but-maintained mechanical character. |
| Machine Tool G3 · TL4 | Polish the large cylindrical workpiece, exposed spindle and table ways; satin supports and service pipework; darker grinder bodies; rough cabinet/filter housings; clean enamel on orange housings. Keep grinding wheels abrasive. | Installed, 24/24 surfaces. Replace/consolidate existing materials within assemblies before introducing any split. |
| Machine Tool G4 · TL5 | Approved reference: functional mix of all four metals plus clean enamel. | 23/24 surfaces, measured 115/128 additional draws. Keep this artifact frozen as the comparison target. |
| Process Chamber G2–G4 · TL3–5 | Clean painted frames; satin jackets and cool services; dark hot vessel/cast parts; polished rods/valves where exposed; rough electrical cabinets. | Installed, 16/16, 16/16 and 20/20 surfaces. All at their limits. Preserve brick/refractory, hot surfaces and process staining. |
| Burner G2–G4 · TL3–5 | Clean exterior paint, satin cool supply hardware, rough control cabinets; small polished stems/couplings. Retain soot and hot-face materials. | Installed, 7/10, 10/10, 8/10. G3 needs surface-neutral replacement. No steam-system changes. |
| Injection lance / electric lance · TL3/4 | Satin cool supports, dark hot lance parts, polished exposed actuator rods, cleaner painted drives/cabinets. | Installed, 8/10 and 10/10. Preserve the hot tip, refractory and cable insulation. |
| Alloy retort · TL5 | Differentiate satin outer shell, rough controls and selected polished fittings; retain dark heat-affected regions and copper where already appropriate. | Installed, 8/8. Existing shell is already metallic (0.8), roughness 0.36; prioritize selective refinement rather than wholesale replacement. |
| Assembly G2–G4 · TL3–5 | Satin frames/benches; dark drives/robot joints; polished transfer rollers and precision probes; rough coated-grey cabinets/panels; cleaner industry paint where already specified. | Built candidates, 7/8, 7/8, 8/8. Preserve the explicit G3 cabinet-grey design and G4 glazing. Surface consolidation needed for G4. |
| Gas Storage G2/G3 · TL3/4 | Cleaner coated tank/sphere shells, satin stairs/platform hardware, dark structural legs, limited polished valve stems, rough control cabinets. | Historical candidates only. Do not make the whole sphere a mirror. Restore source and close historical stair/support defects before re-export. |
| Particulate Filter G2–G4 · TL3–5 | Satin cyclone/duct surfaces, rough sheet collector and electrical enclosures, dark fans/airlock drives, limited polished service fittings, cleaner chemistry paint. | Historical candidates only. Keep dust staining localized at flow/outlet regions; historical hopper-transfer/access defects still need closure evidence. |
| Compressor G2–G4 · TL3–5 | Satin cool receiver/tubing, dark compressor castings, polished shafts/rods, rough cabinets, clean painted guards. | Built candidates, 9/10, 10/10, 8/10. Prioritize the few large visible finish differences. |
| Generator G2–G4 · TL3–5 | Clean painted casing, dark frame/casts, satin cooling services, polished shaft ends, rough cabinets. | Built candidates, 10/10, 10/10, 9/10. Preserve copper windings and insulating materials. |
| Rolling Mill G2/G3; Drawing/Extrusion G2/G3 · TL3–5 | Polish working rolls/dies and exposed rods; dark heavy stands; satin service hardware; clean guards and rough cabinets. | Built candidates: 10/10, 10/10; 9/10, 10/10. Keep process wear and hot material distinct. |
| Hydro / HSW turbine · TL3/4 | Satin casing/hardware, polished visible shaft, dark wet/cast components, rough panels where present. | Built candidates, both 8/8. Small visual benefit if most precision machinery is enclosed. |
| Dam 4×2 through 8×2 · TL4 | Restrained metal upgrade to gates, actuators, railings and controls only. | Built variants, 6/8 each. Preserve concrete/stone; reuse one family mapping rather than five separate treatments. |
| Steam / supercritical / sCO2 turbine families · TL3/5 | Later: satin cool casing, dark hot alloy, polished shaft/couplings, rough cabinets, clean paint. | Built candidates; budgets range 4/8 to 10/10. Deferred with the steam work; no coupling or port fixes in this pass. |
| Process heat recovery G2 · TL3 | Later: satin accessible cold-side services, rough cabinets, dark hot hardware; retain insulation and process staining. | Separate worktree candidate, 29 reported surfaces; its current budget is not in this branch's candidate spec. Reconcile ownership/contracts first. Steam work remains deferred. |

## Necessary shared changes before broad application

1. **Make the finish roles reusable deliberately.** The new tokens currently permit only `machine_tool`, TL3–TL5. Extend the explicit family allowlist for each adopted family and move assignment logic into a reusable helper with per-family component maps. Do not copy G4's object-prefix rules to unrelated builders.
2. **Preserve factory output.** `building_finish.gd` already respects `preserve_finish` for roughness. `power_factory.gd:62` still unconditionally sets normal strength to 0.16, which would flatten the intended difference between subtle polish (0.04) and rough sheet (0.22). Respect authored normals for the new tokens. Audit the power, retort and workshop paths with actual imported textures. Name distinct finish variants distinctly because power/retort cache materials by name and industry.
3. **Apply UV and weathering changes only to changed surfaces.** G4's helper multiplies all mesh UVs and neutral weathering in its collection. Reusing that whole loop could disturb refractory, abrasives, concrete or glass on another asset. Define physical texture scale by component, and preserve semantic vertex colours. G2/G3 already multiply some iron UVs by three; blindly applying another factor of four would overscale their grain.
4. **Budget surfaces per moving group.** Export merges by assembly/material. A shared material can still cost several surfaces across articulated groups. Many assets have no headroom. Replace or merge existing finishes first; use two or three metal roles on low-budget assets rather than force four. Keep geometry, port markers, pivots and LODs unchanged.
5. **Share texture resources at installation.** Five new finishes currently mean fifteen 512px maps, plus the small sky cover. Embedding them is convenient for portable candidates; check that installed externalized maps reuse a common resource path rather than silently duplicate textures for every building. Measure loaded texture memory as well as draw calls.
6. **Treat the environment as a shared game change.** The G4 branch's sky-cover change already affects every asset using that scene environment; it is not stored inside their GLBs. Integrating that one change should happen once, with representative TL2 and TL3–5 daytime/nighttime comparisons. The Blender review rig is separate and also needs consistent use across the review rows. No per-building reflection probes.

## Bounded rollout and acceptance

First produce a material-only G2/G3 comparison beside the approved G4. Reuse their approved geometry and exact reference renders; preserve the original artifacts. Next take one installed thermal family (process chambers), then burners/lances/retort. Follow with assembly and other mechanical candidates. Restore the gas/filter sources and resolve their recorded geometry issues before calling those new versions accepted. Steam-related work stays deferred.

For each family: build into a new stage; compare old/new under identical camera, tint and reflection environment; inspect close and strategy views in Godot; verify effective roughness/normal maps after the relevant factory; rerun unchanged surface/triangle/coverage/port/ladder gates and runtime draw/texture measurements. Include at least one nighttime view and a TL2 reference to catch shared-lighting regressions. New material acceptance does not imply animation acceptance. Existing G2 ground contrast remains 0.09 against a 0.10 gate in the G4 ladder capture; keep that failure visible while addressing its new material treatment.

No other building materials or geometry were changed in this review. No new image generation or Blender builds were needed.
