# Metal Refinery G1 attachments · TL4

The [metal schedule](../../paths.html#metals) covers 47 casting and cooling orders in the core and 94 specialist orders across four bays. Each site has two jobs and runs at 1.5× speed on G1 or 3× on G2. Standalone machinery keeps its original recipes.

| Specialist | Matching orders | Equipment and operating motion |
|---|---:|---|
| Smelting | 18 | Convey the burden to a sealed [smelter](https://www.metso.com/globalassets/210609_mo_dc_smelting_brochure_update-lr.pdf). Enclose the furnace exhaust and light the tap during operation. |
| Alloying Chamber | 58 | Transfer molten iron into a recessed receiving ladle, lift by its trunnions, move a car to a [ladle furnace](https://www.primetals.com/en/portfolio/solutions/steelmaking/secondary-metallurgy/) and lower the electrodes. |
| Wet refining | 13 | Enclose the leach circuit in a bund. Stirred vessels, a [thickener](https://www.metso.com/portfolio/high-rate-thickener/) with a slow rake and a press represent recovery from concentrates. |
| Electrolysis | 5 | Insulated cell banks and rectifiers. Base the visible handling cycle on a [copper tankhouse](https://www.metso.com/metals-refining/hydrometallurgy/copper-electrorefining-technology/). Copper is the visual example for multiple metals. |

Each TL4 module occupies 40 × 60 m, 2,400 m², 20 × 30 tiles, with a 40 m height limit except for the 45 m G1 blast furnaces. Centre the pivot on the slab at grade. Face the inner edge towards the core. Keep all four edges open. Use the former service wing space for freestanding machinery, braced equipment stands and maintenance access. Two operator positions per module, a clear 1.5 m access aisle and controls about 1.1 m high. Use painted green and oxide steel frames, galvanised ducts and ochre railings. Keep sheet metal covers local to vulnerable equipment and drain them away from hot processes.

Core station centres sit at X ±20 m, Y ±30 m, Z 1.52 m in Blender. At the midpoint of the long inner edge, leave the 4 × 6 m interface clear for a supported service manifold. Install the Alloying Chamber at east south to receive the core's molten channel. Retain the other four fittings at that station. Keep liquids segregated from molten metal. Verify geometry, rotation, grades, animation and performance before integration. Use the current industrial attachment export and LOD budgets as the baseline.

One built-in ImageGen revision based on the [earlier sheet](../attachments-g2/concept.png) and the [installed G1 refinery](../../../../../../../art_source/industrial_cores/large/metals/front.png). [Exact prompt](prompt.txt). Review before Blender modelling.

## Automatic casting layout

Completion of either Smelting or the Alloying Chamber replaces the process chambers beside the hall with two casting chambers. One or both attachments use the same pair of lines. Wet Refining and Electrolysis alone leave the core unchanged. The wing uses the original footprint and job slots.

Each front station has a raised return at 6.27 m. Smelting feeds a covered cross-span. The lower 1.52 m outlet at the Alloying Chamber remains available for direct iron. The two casting lines lead from the pouring vessels through the mould beds into the cooling baths and discharge rollers. A chain transfer joins both lines to the rear loading hall at 1.22 m. The [comparison](index.html#dispatch) shows both grades.

G1 hot bays use a 45 m blast furnace, measured to the charging frame. The 12.4 m Smelting hearth and the 7.76 m Alloying hearth use the shoulder, steel shaft and flared charging cap of the standalone G2 furnace. Both shafts taper to 54.4% of hearth diameter at the throat. On G2 cores the same attachment orders use two electric shells and a shared 15 m electrode head. Both bays use one guided ladle lift. Smelting pours directly into the return. Alloying alone adds a process chamber with its own side tap. The [flow views](index.html#flow) give the measured lift travels and channel elevations.

The G1 conveyor feeds the charging tower. In G2 the scrap incline supplies a preheating conveyor with side chutes to both shells. When running, the feed moves and the ladle fills at its low stop, rises and discharges at its upper stop. The Blender stills show the upper stop. The animated equipment illustrates the existing batch orders without creating additional intermediate goods. Wet refining and electrolysis retain the G1 layout.

## Concept review

[Revised sheet](concept.png) · Author review before modelling. All four service wings are gone. Braced open stands, accessible control boxes and local weather hoods replace the enclosed buildings. Keep the ore conveyor, ladle cars, broad thickener and closely spaced cathode banks as the distinguishing silhouettes.

The steelmaking channel appears to approach the ladle below its lip. Recess the receiving car, bridge the rim with a supported spout and check crane and car clearance before export. Verify the pad dimensions, four orientations, access and connection heights against the core meshes in Blender. The illustration is unscaled.

## Second pass · process coverage

The [review gallery](index.html) includes first-pass comparisons for each module and the assembled site. Each yard represents a family of recipes. The machines show alternative processing routes together. A single order need not use every machine.

* **Smelting** keeps the original skip and tap visible from the front. The blower, regenerative stoves and bustle pipe feed the furnace through a row of tuyeres. Rear condensate receivers extend the gas-cleaning side of the model. The [Primetals blast furnace equipment guide](https://www.primetals.com/fileadmin/user_upload/content/01_portfolio/1_ironmaking/blast-furnace/SOLUTIONS_FOR_BLAST_FURNACES.pdf#page=12) informed the hot-blast layout.
* **Alloying Chamber** adds a trunnion-mounted converter, a lance lift, an enclosed flux elevator and [converter gas collection](https://www.primetals.com/en/portfolio/solutions/steelmaking/converter-steelmaking/gas-recovery-for-ld-converters/). Rear travel stops separate the crane from the fixed lance tower. The front apron holds a ladle dryer and two scrap skips. The core channel has a 468 mm fall over 12 m and clears the refractory rim by 328 mm.
* **Wet refining** adds three [solvent extraction](https://www.metso.com/metals-refining/hydrometallurgy/solvent-extraction/) stages, two jacketed precipitation tanks, local containment and two filter-cake skips. The coloured solutions distinguish the stages. Red cake represents residue from the bauxite route.
* **Electrolysis** retains 20 cells and a separate nine-ring plating rack. Ceramic supports carry the copper returns. The bridge has looped power cables and the rack has flexible shunts. Outer headers collect mist. The four lower rings enter the electrolyte by 308 mm.

The material pass separates heat scale, worn enamel, exposed copper, brushed sheet, refractory brick, cast concrete and liquid finishes. The molten surfaces have a hotter centre and darker floating crust. The assets show one operating pose. The review does not simulate fluid flow, crane movement or recipe switching.

### Rebuild

From the repository root, run each bay in a fresh process, then build the paired core scenes.

```sh
D=tools/blender/industrial_cores/large
for core in metals metals_g2
do
  blender -b -t 5 --python-exit-code 1 --python "$D/build.py" -- "$core" source-only || exit 1
done
blender -b -t 5 --python-exit-code 1 --python "$D/build_casting.py" || exit 1
for bay in smelting steelmaking wet_refining electrolysis smelting_g2 steelmaking_g2 mounted_steelmaking_g2 attached
do
  blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/metal_bays.py -- "$bay" || exit 1
done
```

Each build checks the occupied plot and height. The steelmaking and electrolysis builds also check the receiving rim and plating depth. Assembly checks compare the actual coupling profiles through all four quarter turns and write the measured errors next to each scene. The original renders under `first-pass/` remain unchanged.

Reopen the six bay files and two complete scenes to check their port data, equipment visibility and clearance along the ingot route with `blender -b -t 4 --python-exit-code 1 --python tools/blender/industrial_cores/large/check_metal_bays.py`.
