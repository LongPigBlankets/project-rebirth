# Furnace G1–G2

Owner request: all furnace grades. The documented ladder has two: Basic/Blast Furnace and Electric Arc Furnace. Coking Furnace belongs to a separate process.

## G1 material refresh

Owner footprint revision: G1 10×10 m, G2 12×10 m. Rearrange the existing G1 55-degree lift, receiving bin and scaffold as a single 30-degree rotated assembly, with a matching inclined charge socket. Retain the furnace body, access and existing material vocabulary. Height envelope 9 m. East ventilation connection at (5,1.05,0). Shared ForgedIron on shaft/frame and lift casing, WorkingSteel on handled/contact parts, FineConcrete only on foundations/feet. Preserve all brick, hot-face refractory, soot and glow maps and their UV/weathering. No new concrete pad or brick type. Bounded topology changes at the rotated charge socket; three LODs, declared ceilings 18k/9k/5k triangles and 8 material surfaces. Geometry must remain unchanged within the material-assignment stage. Baseline remains recoverable. Compact legacy save layout is a separate existing asset, not another grade.

## G2 design

CONTRACT.json is the resolved, authoritative geometry contract. source-brief-g2.json preserves the original draft; its 5×5 footprint and stale ports are superseded. New TL4 electric arc furnace; no existing model was located. Three graphite electrodes, cooled steel vessel with rough grey panel faces, satin trim and a painted lid, hydraulic cradle, mast with individual electrode arms, transformer and buswork, supported fume duct, coolant manifolds, charge/flux handling, slag door and tap launder. Shared finishes only, restrained metallurgy blue; refractory remains different from structural concrete. G2 footprint 12×10 m, air at (6,1.05,0). Align east boundary centres on upgrade: G2 centre shifts 1 m west in G1 local coordinates, expanding only to the west. This is a future placement contract, not a runtime upgrade implementation. Original long and compact save assets remain untouched. This is a static appearance candidate; named groups are not proof of working animation.


G2 source inconsistencies resolved for modelling: the detailed shell description controls rim height 5.4 m and lid crown 6.3 m; the draft hero's 6.4 m rim is stale. A visible powered skip lift takes scrap from the 0.8 m input to the lid charging crescent; a conveyor alone cannot lift it. Flux has its own small elevator before gravity delivery, and both cool-water supply and return circuits are depicted. Provision a south coolant return port beside the inlet; no once-through cooling fiction. Geometry is reviewed at rest; moving groups need motion certification before animation integration. New G2 authoring ceilings: 65k/34k/18k triangles and 40 surfaces including separate assemblies. Heights ≤12 m.

Engineering references: [Danieli FastArc](https://www.danieli.com/en/products/products-processes-and-technologies/electric-arc-furnace_26_83.htm), [Danieli water-cooled elements](https://www.danieli.com/en/products/processes-technologies/product-lines/danieli-own-brand-water-cooled-elements_26_132.htm). These support electrode and cooled-panel layout, not a performance guarantee.
