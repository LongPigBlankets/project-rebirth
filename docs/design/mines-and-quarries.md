# Mines and quarries

**Design brief.** Open pits, deep shafts and quarries use the same four site metrics. Each site has a finite set of seams, with six as the proposed maximum. A seam is a selectable working area. It can represent a vein or underground level, an open-pit bench, or a quarry face. Each seam has its own access route and material profile. Existing mines use the same layout, with some routes or modules requiring repair.

Mines are map locations. A player places Mine Control at a deposit and links individual modules within its operating radius. A whole-mine layout can supply an initial arrangement. The [mine module briefs](mine-module-briefs.md) cover placement on flat and steep ground, equipment grades, working connections and effects on the four site metrics.

## Site concept mockups

Six assembled layouts for visual review.

| Open pits | Deep shafts | Quarries |
| --- | --- | --- |
| [Working open pit](../../.asset-image/mines-and-quarries/concepts/working-open-pit-v1.png) | [Working deep shaft](../../.asset-image/mines-and-quarries/concepts/working-deep-shaft-v1.png) | [Aggregate quarry](../../.asset-image/mines-and-quarries/concepts/aggregate-quarry-v1.png) |
| [Reopening an old pit](../../.asset-image/mines-and-quarries/concepts/reopening-open-pit-v1.png) | [Reopening an old shaft](../../.asset-image/mines-and-quarries/concepts/reopening-deep-shaft-v1.png) | [Dimension-stone quarry](../../.asset-image/mines-and-quarries/concepts/dimension-stone-quarry-v1.png) |

The working open pit has a [Blender source for review](../../.asset-image/mines-and-quarries/working-open-pit/builds/working-open-pit-v1.blend) with independently placeable pit, sorting plant and loadout collections. The [assembled view](../../.asset-image/mines-and-quarries/working-open-pit/renders/open-pit-v1-site.png) and [surface plant detail](../../.asset-image/mines-and-quarries/working-open-pit/renders/open-pit-v1-surface.png) show how they fit together.

## Four player-facing metrics

| Metric | What the player sees | What changes it |
| --- | --- | --- |
| Seams accessible | Open seams out of the site's maximum, with depth or lateral reach shown on the site plan. | Extend a ramp or shaft, open a crosscut or quarry face, drain flooded workings, or restore a blocked route. |
| Parallel seams in use | Selected working seams, their identities and the combined extraction multiplier. Only accessible seams can work. | Assign or pause faces. Haulage, hoisting, ventilation where needed, and staffing support simultaneous working. |
| Seam quality | For each seam, the ore share of all material and the G1/G2/G3 distribution within its ore. Show the blended profile for the selected seams. | Surveying reveals profiles. Selecting different faces changes the blend. |
| Processing | The selected recovery process, target grade and forecast output of waste and each product grade. | Sorting controls ore recovery from mixed material. Concentrate Beneficiation recipes target the output grade. |

Collapse risk is a condition attached to a seam or shared access route. Show it alongside the affected workings, with the seams at risk and the reinforcement or repair action available.

## Parallel extraction

| Working seams | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Combined extraction multiplier | 0× | 1× | 1.8× | 2.6× | 3.4× | 4.2× | 5× |

Apply the multiplier once to the site's one-seam extraction rate. Opening another seam gives the player another choice of material even if they keep the same number working. As a starting assumption, active seams contribute equal amounts of raw material. If extraction assignments later differ by seam, weight the blend by actual raw tonnage.

## Output calculation

1. **Extract bulk material.** Multiply the one-seam rate by the parallel multiplier. Divide that site's raw output among the working seams.
2. **Split ore from rock and dirt.** Each seam supplies a geological ore fraction. Apply the selected process's recovery to that ore. Recovered ore enters the grade split. The remainder goes to spoil or rejects, including any unrecovered ore. Show the recovered ore percentage against the whole feed so the player can see the effect of a sorter.
3. **Distribute the recovered ore across G1–G3.** Each seam's three shares total 100% of its ore. Add actual quantities per grade across seams. A small rich vein can contribute more high-grade ore than a larger amount of poor feed. For a stone quarry, use the quarry product's grade labels on this same split.
4. **Apply the target-grade recipe.** The player can keep the natural mix or select, for example, a G2 or G3 target. Each eligible beneficiation, chemical or electrochemical recipe defines its feed, grade yields, rejects and costs. Show the resulting tonnes per grade, including useful off-target output. Put losses into a named reject or tailings stream. A higher target can trade saleable tonnage, throughput or consumables for a richer product. Recipe yields and costs are balance values.

Grade targets apply to the primary ore. Iron ore uses G1–G3. Incidental materials such as tungsten or antimony may be recovered when present in the host feed. Account for them within the extracted mass and report actual recovered quantities. The player cannot specify a byproduct percentage through seam assignment, sorting, beneficiation or a chemical recipe. The [source roster](goods-recipes-catalogue.md#sources-for-mining-and-recycling) defines which materials can have dedicated deposits.

### Worked example

Suppose one seam supplies 100 tonnes of mixed feed per shift and three similar seams are worked. Together they yield 260 tonnes. With 40% geological ore and 80% recovery, the sorter delivers 83.2 tonnes of ore, or 32% of the total feed. The other 176.8 tonnes go to rejects. Given a natural ore mix of 50% G1, 35% G2 and 15% G3, that is 41.60 t G1, 29.12 t G2 and 12.48 t G3 before targeted treatment.

Improving recovery to 90% gives 93.6 tonnes of ore and 166.4 tonnes of rejects from the same feed. The player can then compare available target-grade recipes for those 93.6 tonnes. If one of the three active seams closes and no replacement is assigned, the multiplier drops to 1.8× and feed falls to 180 tonnes per shift. If the closed seam had a different profile, the grade forecast changes as well. Only the parallel multipliers in this example are fixed by the design.

## Proposed module families and grades

Install one access family per site. The remaining families can be added independently when a deposit, bottleneck or product justifies them. A higher equipment grade retains the earlier capabilities in its family. Equipment grades and ore grades are independent. **Access** counts reachable seams, **parallel** counts seams that can work together, **quality** describes the geological feed and **processing** changes recovered output. Pits and quarries in these tables are surface workings.

### Access and site-specific equipment

| Module | Sites | G1 | G2 | G3 | G4 | Effect |
| --- | --- | --- | --- | --- | --- | --- |
| Pit development | Pit | Starter cut and cart ramp | Switchback ramp to a second bench | Multi-bench haul road | Deep perimeter ramp network | Access by depth and lateral reach. |
| Shaft development | Shaft | Timber shaft collar and first landing | Lined shaft and second landing | Multi-level shaft with crosscuts | Deep shaft extension and branch levels | Access by depth and branch. A hillside portal can serve as an alternative entrance where terrain permits. |
| Quarry development | Quarry | Starter working face | Access terrace to a second face | Multi-bench quarry road | Linked terraces across the deposit | Access by exposing more stone faces. |
| Shaft Depth Works | Shaft | Salvaged-steel hoist and shallow sump pump | Longer-travel braked cage and powered level pump | Counterbalanced hoist and staged lift pumps | Multi-level dispatch and monitored duty/standby pump stations | Access extends to developed seams within hoist reach and pumping capacity. Parallel working may be limited by vertical freight capacity. |
| Underground ventilation | Shaft | Single-face duct and blower | Powered main fan | Sectional fans and branch ducts | Monitored multi-level fan network | Parallel, limited by ventilated faces. Restores access where an existing level lacks usable air service. |
| Block handling | Quarry, dimension stone | Hand derrick and slings | Powered derrick | Travelling block gantry | Integrated block cutting and handling line | Processing, through intact-block yield by product grade. An aggregate quarry can use the crusher and screen route. |

### Shared mine infrastructure

| Module | Sites | G1 | G2 | G3 | G4 | Effect |
| --- | --- | --- | --- | --- | --- | --- |
| Survey and assay | All three | Prospecting bench and grab samples | Channel sampling and assay shed | Core drilling and assay lab | Instrumented survey and block model | Quality information, from a rough ore-share estimate to a forecast of G1/G2/G3 by seam. Lets the player select a better blend. |
| Haulage and loadout | All three | Barrow tip and small bin | Mine tubs and transfer hopper | Powered bulk conveyor and bins | Multi-line dispatch and loadout | Parallel. Carries the combined raw output of the assigned faces. |
| Mine Support | All three, with underground and surface placements | Tunnel Support (timber portal sets) and Quarry Wall Support (1–3 crib tiers, straight or with a 45° or 90° reinforced corner) | Steel sets / retaining structures | Bolts and mesh / anchored face protection | Lined critical sections / monitored stabilised slopes | Protects access and, indirectly, parallel working by lowering collapse risk on assigned faces or routes. |
| Rehabilitation yard | All three, when damaged | Clearance gang and hand winch | Powered recovery winch and repair shed | Heavy clearance and rebuilding plant | — | Restores access to blocked seams and returns damaged shared services to use. Grade governs repair capability and time. |
| Mine Waste Handling | Pits, shafts and quarries | Rock tip, two-cell settling basin and ducted gas-handling skid | Segregated reject bays, thickener and return sump, with dedicated gas treatment lines | Mechanised tip and reclaim hopper, filter press, water recirculation and monitored gas treatment | — | Provides processing capacity for solid, liquid and gaseous waste streams. Separate capacities let a full rock bay or unavailable gas outlet constrain only the routes that depend on it. |

### Shared processing lines

| Module | Sites | G1 | G2 | G3 | G4 | Effect |
| --- | --- | --- | --- | --- | --- | --- |
| Ore or stone sorting | All three | Picking floor | Picking belt and reject chute | Sensor-assisted sort line | Multi-stream automatic sorter | Processing, first split. Adjusts recovered ore or saleable stone versus rock and dirt. |
| Crushing and sizing | All three, broken material | Jaw crusher and size screen | Fine grinder and classifier | — | — | Processing prerequisite. Controls feed size for the next recipe; a quarry can also sell sized aggregate. Reuse the Crusher G1/G2 machines. |
| Concentrate Beneficiation | Pits, shafts and mineral quarries with suitable feed | Physical separation using a hand jig | TL3–4 powered gravity separation, metered batch leaching and hydraulic filtration | TL4–5 physical and chemical routes plus electrochemical conditioning and selective flotation for compatible ore | — | Processing changes the concentrate grade mix and yield. Ore Sorter G1 connects directly to the west feed of all three installed grades on a level bench. Each upgrade retains the earlier recipes. Recipes that produce metal remain refining recipes. |

### Proposed capacity rule

For a first balance pass, the four access grades can reach up to **1 / 2 / 4 / 6** seams, capped by the deposit and the routes actually open. The four haulage grades can serve up to **1 / 2 / 4 / 6** active seams. A shaft applies the same starter capacities to its hoist and ventilation. Use the lowest applicable service capacity, then let the player choose any number of accessible faces within it. Flooding and shared routes can constrain particular faces independently. A basic windlass and single-face ventilation can be bundled with the starter shaft so it works at G1.

For example, a G3 shaft with four open levels, G3 haulage, a G2 hoist and G3 ventilation can work **two seams at 1.8×**. Upgrading the hoist to G3 permits three at **2.6×** or four at **3.4×**. An assay upgrade changes which pair the player might choose. Adding a sorter changes recovered ore share; a suitable beneficiation recipe changes the product-grade mix. The capacity thresholds and proposed mine-specific ladders are design proposals. The six parallel multipliers above are owner-specified.

## Collapse and reopening

A collapse temporarily closes one seam, or several when they share a failed route. Retain each seam's remaining resource, grade profile and previous development. Remove affected seams from the active set, recalculate the multiplier and blend, and let the player assign another accessible seam or repair the route. A collapse on an idle seam can reduce available choices while current output continues.

Reinforcement is preventative and targeted. The site plan should identify the vulnerable section, its risk over a stated period and which seams depend on it. Repair is a separate work order with a material cost and duration. For example, reinforcing one shared shaft section can protect access to three levels, while shoring a single face protects only that working. Exact probabilities, repair costs and durations remain open for balancing.

An existing pit might start with an intact sorting floor, two usable benches and a washed-out ramp to a third. An old shaft might retain a headframe and known seam assays but need its hoist repaired and a level drained. Reopening reuses the same access, repair and processing rules as a newly developed site.
