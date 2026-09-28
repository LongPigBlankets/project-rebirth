# Condenser G3 — terminal cryogenic grade

G3 is the terminal TL5 appearance rung: a vacuum cold box, separate phase separator and enclosed refrigeration package, with a front service exchanger that retains warmer duties. This is a compact game arrangement, not a vendor capacity claim or a complete air-separation plant. G2 appearance was accepted by the owner; its source and GLB remain unchanged.

## Upgrade contract

The G2 and G3 candidates have identical ports, 3×3 tile / 6×6 m footprint and 6.8 m maximum headroom. West gas inlet remains at 0.45 m, east gas outlet at 0.45 m, south coolant pair at 0.65 m, north-west condensate at 0.65 m, and invisible north electrical utility at 1.05 m. The builder asserts equality against the G2 candidate. This establishes geometric compatibility; actual recipes, construction costs, upgrades and operating interlocks are not added by this appearance pass.

The coolant pair retains G2's single logical coolant connection. Separate return metering remains future network work. The legacy carries lists remain unchanged for compatibility; new cryogenic liquid goods and recipes require an explicit future data change. G1→G2 still has the already-documented electrical, outlet and headroom requirements.

## Silhouette revision after owner feedback

The first G3 read smaller than G2 despite a similar maximum height: its thin relief pipe occupied the top, while the separator stopped at about 4.33 m. The main cold box now grows from 1.7 to 2.2 m diameter, its straight barrel is 5.0 m long, and its dished head reaches 6.595 m. The separator grows from 1.0 to 1.3 m diameter with a 4.9 m barrel and head at 6.493 m. Lifting lugs reach 6.745 m, within the unchanged 6.8 m envelope.

This puts substantial equipment across the upper silhouette. A straight upper vapour bridge and mid-level transfer bridge connect the vessels. Enlarged support skirts retain the drain aperture; coolant/refrigerant routes and jacket fittings move with the larger shells. A larger ground-level control cabinet keeps the equipment readable. No new fluid circuit or throughput claim is introduced by this change. The previous G3 render remains on the review page for comparison; G1 and G2 artifacts are unchanged.

## Engineering and geometry

Process flow selects the front warm-service exchanger or the cold box. Cryogenic feed proceeds to the phase separator; returning vapour passes through the cold box's recuperator before reaching the shared gas outlet. The warm drain and cold product each have isolation valves before the common condensate collector. Dirty wet feed must be kept out of the narrow cryogenic core; feed preparation and mode interlocks are requirements for future gameplay work.

The closed oil-free reverse Turbo-Brayton loop has a motor/compressor, water aftercooler, recuperator and enclosed expander. The external water circuit rejects heat at the aftercooler. A separate closed secondary loop serves the front exchanger in warm mode. Process, refrigerant, secondary coolant and heat-rejection water do not share a fluid passage. No temperature or throughput is inferred from the compact geometry, and a liquid-nitrogen label does not imply hydrogen liquefaction.

Cold machinery sits inside insulated jackets. The editable Blender source includes simplified internal envelopes, excluded from the GLB; exterior machinery is static and makes no working-animation claim. No permanent frost is applied to sound vacuum jackets. The large smooth pressure jackets use dished heads and face-assigned finish bands rather than overlapping decorative shells.

The phase-vessel skirt has a real aperture for its bottom outlet. The relief pipe has an offset structural stanchion and connecting brackets, distinct from the normal process outlets. Cast-in electrical conduit lies inside the slab with visible connection tails. The horizontal exchanger has concave saddles and straight axial inlet/outlet entries. The low guard protects accessible valves; removable jackets and lifting lugs represent maintenance access without adding a ladder to sealed equipment.

## Materials and acceptance

Chemistry forest-green enamel marks the waist bands and motor. Satin steel dominates the jackets and pipes, polished metal is limited to dished heads, rings and fittings, dark alloy distinguishes the compressor package, and the control cabinet remains matte. The slab uses shared FineConcrete textures at the common metre scale. TL5 weathering is restrained; no new texture family is required.

Strict limits were set before the first build: 44,000 / 24,000 / 11,000 triangles for near / medium / far, 14 total surfaces including port bands, and visible draw-call delta ≤70 in the isolated preview. Legibility remains a measured report plus owner visual review. Render and runtime measurements appear in REVIEW.md.

Selected routes are checked against all authored meshes at all three LODs; intended nozzles, branches, valves and shoes are listed explicitly. Every filleted elbow must have centreline radius above 1.05× its outer radius. These are surface-intersection and bend guards, not a pressure-system certification, volume-containment proof or motion-sweep test. Owner visual acceptance remains pending. No live asset is replaced.

## Validation caveat

The scoped candidate validator has no errors or warnings. The older brief validator still flags every electricity entry as a visible connection, even when its token uses `none_inboard_box`. G3 retains G2's invisible electricity contract and emits no fluid fitting there; the Godot contract tests verify the candidate. That existing brief-validator diagnostic is recorded, not silently described as a fully clean batch. Unrelated batch diagnostics are outside this grade.

## Primary references

- [Chart brazed-aluminium heat exchangers and cold boxes](https://www.chartindustries.com/Products/Brazed-Aluminum-Heat-Exchangers): insulated cryogenic exchange and recuperation.
- [Air Liquide cryogenic technologies](https://engineering-technologies.airliquide.com/technologies/cryogenics) and [Turbo-Brayton brochure](https://advancedtech.airliquide.com/sites/alat/files/2021/09/14/turbo-brayton_brochure_en_06.21_sd.pdf): closed oil-free refrigeration, compression heat rejection and recuperative expansion cycle.
- [Chart vacuum-insulated piping manual](https://files.chartindustries.com/14736238_VIP_Product_Manual_ws.pdf): vacuum-jacketed transfer piping and service interfaces.

The selected arrangement is an interpretation of those component roles, not a reproduction of a manufacturer's engineered plant.
