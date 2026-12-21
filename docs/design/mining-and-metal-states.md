# Mining, recovery and metal states

Design for review. The operating rules below supersede the earlier proposal for four ore grades. Quantities, recovery rates and module unlocks are starting values for playtesting.

## What the player sees

1. **Survey a deposit.** A coarse survey might report “Iron dominant · probable lead · possible trace minerals”. Better sampling narrows the estimate for each vein, for example 45–65% iron and 10–20% lead. Surveying never identifies an individual load.
2. **Extract Mixed Ore.** Each cut removes a finite parcel of material from the selected layer. The map determines its composition before extraction. The player sees only mass, origin and any survey estimate. Mixed Ore is temporary bulk cargo. No ore has a grade.
3. **Sort at the mine.** Only recovered material gets a name. The first hand sorting station works without electricity or a finished metal input. A survey prediction is never a guaranteed output.
4. **Improve recovery.** Sorting separates exposed material. Beneficiation liberates smaller inclusions. Advanced modules allow a target mineral. Recovery improves at a cost in throughput, water, power or recovery of other minerals. Report the recovered weights, residue and rolling yields by source. Do not display the true remaining composition.
5. **Smelt the recovered ores.** Each identified output, such as Iron Ore, can be stored or hauled separately. An iron-rich feed may also yield Galena, Bauxite and Cassiterite. One Mixed Ore input can supply multiple outputs without rerunning the same extraction.

## One illustrative 100 kg parcel

The hidden contents for this design example are 55 kg iron-bearing ore, 15 kg lead-bearing ore, 10 kg bauxite, 5 kg cassiterite and 15 kg barren rock. The player sees one 100 kg load. These rows are alternative ways to process that same load.

| Route | Iron Ore | Galena | Bauxite | Cassiterite | Residue | Trade-off |
|---|---:|---:|---:|---:|---:|---|
| Hand sorting | 30 | 0 | 0 | 0 | 70 | Labour only, dominant ore |
| Mechanical sorting | 42 | 8 | 0 | 0 | 50 | Crushing and shaft power |
| Balanced beneficiation | 48 | 12 | 7 | 2 | 31 | Water and power, broad recovery |
| Tin priority | 41 | 10 | 6 | 4 | 39 | Twice the tin, less of the other ores |

These are example recoveries, never a fixed recipe for every deposit. Recovery of tin in the last two rows rises from 40% to 80% of the tin present. If a vein contains no tin, selecting tin cannot create it.

**Accounting.** Store constituent masses privately per lot. Splitting, mixing, transporting, cancelling or reloading must conserve every constituent. Carry small fractions forward. On completion deduct the original feed once, credit every recovered output once and move the remainder to residue. Treat coarse barren rock as Spoil. Keep recoverable material in a hidden residue lot for a later pass with better equipment. Apply improved recovery only to the unrecovered balance and cap cumulative recovery at the new process limit. Repeating the same operation cannot create more ore. A separate tradable Tailings good remains optional.

**Starter site.** Retain the 2 m cover and ten extraction units per exposed block. Digging leaves Dirt. Replace the endless hematite seam with a finite iron-rich vein. Guarantee enough accessible iron and hand sorting capacity for the first tool chain. Allow small batches from the first cut, without waiting for a 100 kg load.

## Recovered streams

Diamond is synthetic only. A deposit may supply graphite or coal for its production chain. No mining, survey or sorting operation yields diamonds. See [diamond synthesis](goods-recipes-catalogue.md#diamond--synthetic-only).

Use one hidden composition system for all mineral veins. Populate only the constituents relevant to that site. Recovery creates an ungraded, named ore stream when a separate furnace or transport step needs it. Avoid creating a new stock item for each mineral species or purity. These families identify possible products, not mandatory contents.

| Recovered material | Next operation |
|---|---|
| Iron Ore (replaces Hematite) | Iron smelting, or the later sponge iron route |
| Copper Ore, Galena (lead) and Zinc Ore | Respective metal works |
| Cassiterite | Primary tin feed from dedicated deposits. Recover smaller quantities as a by-product when sorting other tin-bearing ores. |
| Bauxite | Refine to alumina for aluminium electrolysis. |
| Chromium and manganese ores | Ferrochrome or ferromanganese with an iron feed |
| Nickel, cobalt, gold, silver and platinum-group ores | Separate the recoverable streams before refining |
| Tungsten Ore | Recover from tungsten-bearing Mixed Ore through beneficiation. The draft uses the approved crystal pair saved in the Tungsten Ore kit. |
| Ilmenite (titanium), molybdenum, tantalum and rare-earth ores | Specialist plants, including expedition production |
| Lithium Ore | Proposed hard-rock alternative for G2 Lithium Salt (carbonate). Keep the brine route. Reagents and yield remain open. |
| Natural graphite | Directly credit Carbon G3. No Graphite Ore or second Graphite stock |

A clean graphite seam can deliver **Graphite (Carbon G3)** at extraction. Disseminated graphite in Mixed Ore needs separation and may require flotation. Both routes add to the same Carbon G3 inventory. G4 remains synthetic graphite. Haul Carbon as loose fine black to dark grey powder in an open pickup bed or a lorry hopper and show Graphite in grade-aware tooltips.

## Metal states and 120 × 60 icons

Keep one identity and its grade through the three states. Only smelting or refining establishes a new metal grade. Casting and cooling preserve it. These are separately addressable recipe outputs and building buffers. A molten or hot cast quantity cannot satisfy a cold-metal order.

| Stage | Display | Logistics |
|---|---|---|
| Molten | Shared crucible + ordinary material icon | Furnace or process chamber to casting mould |
| Hot cast | Shared hot plate or ingot + ordinary material icon | Casting mould to cooling rack |
| Cooled | Ordinary material icon | Stock, ground and vehicles |

Each hot pair is one 120 × 60 slot with two adjacent 60 × 60 illustrations. Scale both halves together. Keep the quantity and grade outside the pair. Use one crucible shape with red, orange and yellow fills for the three melting ranges. Use the existing hot cast steel illustration as the shared cast marker. The material half supplies the variation, including cubes, plates, beams and coils. No separate molten cube or cast coil artwork. Reuse this convention in recipes, resource panels, tooltips and the eventual graph.

The recipe review uses red below 800 °C, orange from 800 °C up to 1,400 °C, and yellow at 1,400 °C or above. These are UI bands chosen for legibility. A G1 cast iron batch uses orange, while refined iron and carbon steel use yellow. Individual elements follow [PubChem melting points](https://pubchem.ncbi.nlm.nih.gov/ptable/melting-point/). For [cast iron and steel](https://matmake.com/properties/melting-point-of-common-materials.html) use their melting ranges. Where the grade represents several alloys, show a provisional band until the recipe specifies a composition.

Apply the two hot states to every castable metal and alloy, including silicon when cast. A recipe can bypass them for solid-state production. Scrap, ores, graphite, refractory compounds and finished parts do not acquire hot variants just because they contain metal. Sponge Iron enters the melt as feed. Reserve the name **Cast Iron** for the cooled Iron G1 material, and use **Hot Cast Iron** for the state.

Example starter route for balancing, with utilities excluded from the mass totals

| Stage | Input | Output |
|---|---|---|
| Smelt | 5 Iron Ore + 1 Charcoal | 2 Molten Iron G1 + 3 Slag + 1 offgas |
| Cast | 2 Molten Iron G1 | 2 Hot Cast Iron G1 |
| Cool | 2 Hot Cast Iron G1 | 2 Iron G1 |

Replace Molten Hematite with Molten Iron. Keep the iron ladder aligned with the live catalogue. A compact starter furnace can complete the three stages internally. Larger lines hand off between modules and pause if the next buffer is full.

## Grade controls

For graded goods a recipe specifies a minimum grade. All qualifying grades start enabled. The player can deselect any of them and choose the lowest eligible stock first by default. A disabled grade is never consumed silently. Show a shortage if only excluded stock remains. Ungraded ores have no grade buttons. Use recovery priorities instead.

Air Gas uses G1 compressed air, G2 industrial inert supply, G3 specialty supply and G4 cryogenic or ultra-pure supply. These are gameplay capabilities. A G2+ order accepts enabled G2, G3 or G4. Protect scarce grades by deselecting them.

Crude oil follows the same input policy. The field determines the incoming grade. The refinery configuration determines the preferred output mix. Illustrative shares for a G2 feed sum to 100 per row. An early column runs its natural split. Additional equipment unlocks the costlier specialist settings.

| Setting | Heavy | Medium | Light | Gas | Residue |
|---|---:|---:|---:|---:|---:|
| Heavy | 55 | 20 | 10 | 5 | 10 |
| Balanced | 30 | 35 | 20 | 5 | 10 |
| Medium | 15 | 55 | 15 | 5 | 10 |
| Light | 10 | 20 | 50 | 12 | 8 |

Heavy supply supports industrial heat and roads. Medium favours transport fuels. Light favours chemical feedstocks at higher power and plant cost. Preview all co-products and their storage space before a run. The player still needs outlets for unwanted fractions. Calibrate the per-grade shifts and the cost of switching after reviewing the recipe draft.
