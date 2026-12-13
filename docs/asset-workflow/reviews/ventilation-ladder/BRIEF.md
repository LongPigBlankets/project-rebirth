# Ventilation G1–G3

Owner instruction: update G1 materials and create G2/G3 directly. No new concept image request. Source briefs are preserved in source-briefs.json; the build contract below resolves stale draft details.

- G1 TL2: preserve installed salvaged scroll, manual crank, gear ratio, optional engine bay, engine, ports and all source geometry. Shared ForgedIron on cast structure; WorkingSteel on contact shafts; preserve brick and wood. No concrete pad added.
- G2 TL4: separate supply and induced-draught scroll fans, aligned direct-coupled motors, intake cassette, extraction canopy, lagged fume riser and service access. Dark frame, satin hardware, sheet metal intake, restrained metallurgy-blue enamel shell.
- G3 TL5: adds Roots booster and liquid-ring backing pump with knockout pot, separator and closed seal-water cooler loop. Retains independent supply and extraction fan paths. Stainless/satin process hardware, grey machinery, clean enamel band and teal status accents. No invented numerical vacuum or efficiency guarantee.
- Every grade: 6×6 m footprint (3×3 tiles). Air west at (-3,1.05,0), exhaust north at (0,3.2,-3), both unchanged. G1 <4 m, G2 ≤7.1 m, G3 ≤7.9 m. Ground Y=0. Ports remain open at their physical mouths.
- Existing brief's direct burner docking claim is false: direct alignment is to furnace/process chamber. Burner requires an appropriately routed duct. G1 already has a curved scroll; G2's progression is electric dual duty, not an invented replacement of a paddle-in-box baseline.
- Canopy and supports stay within the footprint. Upper platform placed toward rear/west for a clear stair route; no rail across its stair landing. Service control handles at human height. Internal plate cooler is a depiction, not a new coolant port/game mechanic.
- Three LODs; proposed authoring ceilings for new G2/G3: 40k/23k/13k triangles and 24 surfaces. G1 retains 16k/8k/4k triangles; material cost measured including optional engine. New budgets are staged review targets, not approved runtime allowances.
- Preserved G1 drive can use its existing snapshot controller. New named rotating assemblies are provided for later integration; no simulation/recipe or new vacuum mechanic is claimed here.
- Review: Blender + ordinary Godot lighting, iso/reverse/top/LOD views, common-scale ladder; explicit shaft alignment and route checks, ports in four rotations, finite geometry, bounds, surface cost and texture presence. Author review, no independent reviewer.

Engineering sources consulted:
- [Greenheck industrial process fans: direct drive arrangements](https://content.greenheck.com/public/DAMProd/Original/10002/IPFPerformance_catalog.pdf).
- [Leybold Roots blowers: backing pump required](https://www.leybold.com/en-us/products/vacuum-pumps/roots-blowers).
- [Leybold Roots operation and bypass protection](https://www.leybold.com/en-ie/knowledge/vacuum-fundamentals/vacuum-generation/how-does-a-roots-pump-work).

Owner cap revision: raise G2/G3 rain caps by 0.30 m, leaving 0.40 m between chimney lip and cap rim. Extend the three stays to meet the sloping cap; chimney and connection heights remain fixed. The resulting maximum heights are 7.09 m / 7.85 m, within the revised 7.1 m / 7.9 m envelopes.
