# Petrochemical Plant G2 · TL6 · installed

The [original brief](petrochemical-brief.md) governs the site, 15 orders, access, animation and connections. [Compare the renders with the approved concept](index.html#cracker). G2 uses its own installed model. G1 keeps its original asset.

## Mechanical layout

Retain the two open compressor bays, four cracking heaters and rear control room. Use four 9–10 m diameter process columns in two staggered pairs, below 60 m. Keep the two cold boxes as separate units. Reserve stair and maintenance space around the new equipment. Model the four large columns as a visual abstraction of a larger separation train. Keep the light-end and olefin separation duties distinct.

## Technology review

- **Fired heaters.** Use ultra-low-NOx burners with combustion air preheating. The upper cassette doors give access to the convection section and the catalyst for selective catalytic reduction, which treats flue gas. [Linde describes these options for steam cracking furnaces](https://www.linde-engineering.com/products-and-services/process-plants/petrochemical-technologies/steam-cracking-furnaces).
- **Heat recovery.** Link the furnace outlet to a transfer line exchanger that rapidly cools the cracked gas while raising steam. The exhaust follows a separate path up the stack. See [Technip Energies, ethylene technology handbook, pages 46–47](https://www.ten.com/sites/energies/files/2026-11/technology-handbook-brochure.pdf#page=24).
- **Process purification.** Connect the blue compressor trains to liquid coalescers, molecular sieve dryers and particulate filters ahead of the cold boxes. Include isolation valves and differential pressure instruments. [Pall explains the two protection stages](https://www.pall.com/en/chemicals-polymers/petrochemicals/cold-section-ethylene-process-challenges.html).
- **Electrification.** Keep the four fired boxes for this concept. Electric cracking is another credible advanced route. [BASF, SABIC and Linde opened a large demonstration facility](https://www.basf.com/global/en/media/news-releases/2024/04/p-24-177.html). A fully electric version would change the furnace design and power demand.

## Blender review

[Editable model](../../../../../../art_source/industrial_cores/large/cracker_g2/cracker_g2.blend) · [Measurements and ports](../../../../../../art_source/industrial_cores/large/cracker_g2/checks.json) · [Site plan](../../../../../../art_source/industrial_cores/large/cracker_g2/plan.png)

The 40 × 120 m plot retains the G1 transfer stations. The two shelters on each side sit 60 m apart, farther apart than in the concept. All 20 mouths align at 1.52 m. Shifting the stair flights towards the central aisle exposes both rows of burner ports. The east filter rack and cold boxes sit inboard of the attachment stations.

Four 9.24 m columns replace the six in the first study. The highest return flange reaches 59.8 m. The four striped stacks reach 58 m. The two raised fan decks have 12 independent rotor pivots each. The three-storey control building has 328 transparent inset panes.

### Heater banks

[Blender close-up](../../../../../../art_source/industrial_cores/large/cracker_g2/hood.png) · [In-game close-up](../../../../../../art_source/industrial_cores/large/cracker_g2/godot-hood.png)

Each of the four transition hoods has brushed stainless panels, chamfered corners and a folded joint around the middle. The exposed return bends use a blue-silver alloy finish with heat-tinted welds. Each side has two rows of recessed louvre panels with folded blades, rails and fasteners.

### Rear outlets

[Tank bank](../../../../../../art_source/industrial_cores/large/cracker_g2/dispatch.png) · [Pipe mouths](../../../../../../art_source/industrial_cores/large/cracker_g2/pipes.png)

Four horizontal tanks beside the control building each have an overhead feed, a pressure gauge, an isolation valve and a dedicated rear pipe. A separate hopper and rotary feeder supply a single pneumatic pipe for loose solids. The larger yellow connection is on the left when looking at the rear.

All five outlets face +Y at Y = 60 m and Z = 0.65 m. The fluid outlets sit at X = −15, −11, −7 and −3 m. The solids outlet sits at X = −1 m. The model records them separately from the 20 side connections. The Blender checks verify the open flanges against their markers and measure tank clearances.

Run from the project root to rebuild G2 and verify both grades.

```sh
blender -b -t 6 --python-exit-code 1 --python tools/blender/industrial_cores/large/build.py -- cracker_g2
blender -b -t 4 --python-exit-code 1 --python tools/blender/industrial_cores/large/check.py -- cracker_g2 cracker
```

## Godot installation

[Game capture](../../../../../../art_source/industrial_cores/large/cracker_g2/godot.png) · [Heaters and fans](../../../../../../art_source/industrial_cores/large/cracker_g2/godot-heaters.png) · [Rear pipe close-up](../../../../../../art_source/industrial_cores/large/cracker_g2/godot-dispatch.png)

The installed G2 asset has 24 independently driven fans and shared cooler housings. The revised Blender source contains 2,207,304 triangles at full detail. The camera captures show the inset glass, stack galleries, tank saddles and separate outlet valves. This was a builder review.

The five outlet markers match the catalogue in all four rotations. Two gas outlets cover the fuel and process gases. Two liquid outlets cover aromatics, methanol, lubricants and solvent. The pneumatic bulk pipe covers sulphur. These are connection points in the existing industrial network. The 15 recipes retain their existing output storage behaviour. The refinery test checks every order, double processing speed, idle and running fans, worker entry and rear connections.

```sh
blender -b -t 5 --factory-startup art_source/industrial_cores/large/cracker_g2/cracker_g2.blend --python-exit-code 1 --python tools/blender/industrial_cores/large/export_core.py
godot --headless --path . --import
godot --headless --path . --script res://tests/petroleum_refinery_test.gd
AGENT_GODOT_WINDOW=1 godot --path . --resolution 1672x1000 --script res://tests/craft_works_capture.gd -- petrochemical_plant_g2
```

## References for the built-in ImageGen revision

1. [First petrochemical study](petrochemical.png)
2. [G2 petroleum heater and exhaust treatment](../../../../../../art_source/industrial_cores/large/refinery_g2/stacks.png)
3. [G2 petroleum process filters](../../../../../../art_source/industrial_cores/large/refinery_g2/filters.png)

## ImageGen prompt

Revise the original first image into one premium photorealistic Blender Cycles isometric asset concept for the TL6 G2 Petrochemical Plant in Project Rebirth. Match the first image's warm studio grey background, industrial architectural miniature quality, generous fine detail, camera facing the front right corner, the complete long narrow 40 x 120 metre concrete slab running diagonally from lower left foreground to upper right rear, all equipment visible, with 5% margin around the entire plant including every chimney tip. Landscape wide. Do not include any labels, panels, diagrams or text.
Make two conspicuous design changes.
1. Replace the skinny cluster of silver towers at the far back with EXACTLY FOUR very substantial, WIDE polished insulated cylindrical separation columns on heavy skirts. Make them countable and considerably fatter than the originals, staggered two by two, each 9–10 metres diameter, with domed shoulders. Vary heights visually from about 36 to 56 metres. The rear pair is highest. Each has 4 to 7 wraparound service galleries with thin safety yellow handrails, plate seams, overhead bent insulated pipes down the sides, instrumentation and substantial connected downcomers. Include bridges between the columns. Keep two ice-blue ribbed rectangular cold boxes, adjacent to the towers. Eliminate the forest of thin process towers. Keep the three-storey glass banded automated control room at the rear right.
2. Upgrade ALL FOUR central oxide red steam cracking furnaces to the sophisticated style of the second reference (use second image for equipment details ONLY). Four independent matching furnaces in a clear two by two square, each with its own slim tall red and white striped flue, four stacks total. The large lower insulated burner boxes retain deep oxide red faces. Give each two orderly horizontal rows of round steel burner registers with small warm orange sight glasses, narrow blue fuel pipes, accessible yellow steel catwalks along each row. Above each firebox, under the chimney, add a visually DISTINCT upper heat-recovery and catalytic exhaust treatment section in dark navy framing with two rows of removable silver louvered cassettes and exposed banks of parallel bright silver U-return tubes like the second image. Transition to the chimney through a tapered silver hood. Large quench exchangers and closed pipes follow the sides. Retain the signature staircases with proper landings.
Add a low two-tier process gas filtration skid inspired by third reference between the compressors and the cold boxes on the near long side. Short brushed-steel filter pots, little green instrument screens, valves, compact blue frame, actual pipework. Show industrial-grade automatic controls, electrical cabinets, cable trays. Retain the two broad fan decks on open steel frames at the FRONT, large exposed blue compressors under them, horizontal drums, and four small pipe transfer shelters, two per long side. Emphasize believable scale, bolted joins, highly legible separation of equipment, solid supports, clean subtle surface variation. No sci-fi, no other buildings, no smoke, no people, no cars, no giant spherical tanks. Keep the whole single asset in frame.
