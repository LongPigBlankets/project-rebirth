# Generator ladder review and G1 finish pass

The owner requested generators next, including a review of whether their original geometry is too simple. The G1–G4 baseline exports were rendered with one camera, scale and reflection environment. This pass finishes G1 first; later grades are assessed, not rebuilt or approved here.

## G1: keep the mechanism; improve materials and one support

The current `electric_turbine` is already the corrected permanent-magnet alternator, not the very early turbine-shaped asset. Its two magnet discs rotate around a fixed coreless stator. Nine fixed coils, twelve poles on each rotor, three phase outputs, coaxial bearings and direct shaft drive are explicitly modelled and tested. A simplified external guard is appropriate for the first grade; adding more external cylinders would not make it a better generator.

The topology is consistent with the [Hugh Piggott axial-flux alternator](https://scoraigwind.com/SEIpics/axial.htm). This is a visual topology comparison, not validation of its rendered winding count, power rating or manufacturing dimensions. The previous [engineering review](../../../generator-engineering-review.md) records the 15 mm stator, 3 mm clearance on either side and prior rotor/stator corrections.

Changes:

- Foundation uses the shared FineConcrete maps and metre-scale projection, instead of the former refractory texture.
- Skids, couplings, brackets and iron hardware use ForgedIron; machined shaft, bushes and fasteners use WorkingSteel.
- Early burgundy paint remains on the guard and bearing/terminal housings. G1/TL2 retains its worn early finish; it does not acquire TL3+ clean enamel everywhere.
- Ceramic/potting, rubber, magnet artwork and copper retain their separate electrical roles and textures. Hidden winding detail remains in the editable source and exploded inspection model, not inside the runtime mesh.
- The electrical dock previously hung from its cables. Two grounded posts now support it from anchored feet on the foundation. The dock and electrical markers do not move.

The 6×6 m site, west/east connection tiles, 1.05 m shaft/dock height, `electric_turbine` save identity and direct 1:1 rotor animation are retained. The exploded inspection GLB is never installed as the gameplay asset. Existing electricity docks are retained under the legacy contract; the newer no-visible-electricity-port rule must be reconciled separately before changing that interface.

## G2: credible dynamo arrangement, poor material separation

The twin belt-driven DC machines already show four field poles, commutators, brushes, belt-tension slides and a common shaft. These correspond to the main DC-generator components described by the [National High Magnetic Field Laboratory](https://micro.magnet.fsu.edu/electromag/java/generator/dc.html). Keep this arrangement unless detailed clearance review finds a specific defect.

The source explicitly reuses concrete on terminal boxes, cleats and meter faces to stay within ten surfaces. Those are different materials and should be separated deliberately. Heavy stone-like iron texture obscures the cast yokes, shaft train and field structure. Next pass: shared foundation, dark cast iron, working steel on shafts/contact hardware, cleaner later-grade paint, correct insulating instrument materials; check belt planes, brushes and support clearances. The existing analytical belt/air-gap assertions are useful but not a full motion/collision test. Catalogue power/voltage/efficiency numbers are game/design assumptions, not established by this artwork.

## G3: retain alternator topology; reconsider finishes first

The source contains an eight-pole salient rotor, stator, geared input, slip rings and DC exciter. It is not merely an empty cylinder. However, its small low machine is visually overwhelmed by two rows of repeated switchgear cabinets. The large generic cabinet blocks and uniform rock-like iron make it read as switchgear surrounding a small motor, rather than a clear upgrade in generating machinery.

Owner follow-up: retain the liked shape, layout and occupied space. Reconsider finishes first and assess whether material separation restores the intended hierarchy before proposing geometry changes. Separate stator casing, working shafts/couplings, dark gearcase, insulation and cabinets. Retain guarded drive paths and service access. Do not enlarge only the visual shell through the existing cable tray or bearing train. The earlier suggestion of geometry revision is deferred in favour of the owner’s material-first direction.

## G4: plausible auxiliary layout, unfinished curved surfaces

The horizontal gas-tight casing, brushless exciter, cooler circuit, seal-oil package and gas-service bottle rack give it more mechanical substance than the first impression. [Siemens Energy's generator range](https://www.siemens-energy.com/global/en/home/products-services/product-offerings/generators.html) supports the distinction between air-, hydrogen- and water-cooled designs; [Siemens generator gas analysis](https://www.siemens.com/en-us/products/process-analytics/set-gga/) documents the need to manage the cooling-gas system. These references do not validate this small compressed model as a full-scale generating set.

Visible problems: faceted large casing/auxiliary cylinders, almost uniform grey/chrome treatment, abrupt box-like support piers, and piping that needs an object-by-object support/junction review. Smooth the actual curved surfaces, refine end covers and supports, then differentiate clean power-coloured cool housings, satin casing, polished working couplings, darker machinery and rough cabinets. Keep the sealed hydrogen system distinct from the cooling-water loop.

G4 already declares an 8×6 m site and a 2.4 m high-speed mechanical input, unlike G2/G3's 6×6 m site and 1.05 m input. This is an existing upgrade exception, not a drop-in upgrade; retain it explicitly while assessing turbine compatibility. Geometry cannot establish hydrogen cooling or seal-oil operation in gameplay.

## Review limits

Only G1 is changed. G2–G4 images are historical baseline assets, newly rendered for assessment; they do not imply current production acceptance or a complete engineering clearance review. The author performed the review; no independent agent, paid image generation or subagent was used. Unknown agent token counts remain null in the ledger. No asset is promoted by this pass.
