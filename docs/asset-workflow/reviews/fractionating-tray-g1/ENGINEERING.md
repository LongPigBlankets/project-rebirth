# Fractionating Tray G1 · TL3 · Bubble-cap section

G1 is a mounted process-column section, not a standalone building. It retains a 2.4m pressure-shell diameter, 2.6m flange-to-flange height, east side-draw nozzle at 0.30m and a north-west manway. The brief's 1×1 tile placeholder was physically smaller than its shell: the scoped packet instead declares a 3.5×3.5m socket clearance envelope and non-placeable 2×2 metadata. No ground pad, ground ports or independent utilities are invented.

## What is built

Three decks at 0.35, 1.10 and 1.85m. Each has 125 caps on the usable part of a 0.17m triangular grid, rather than forcing the approximate 150-cap prose into downcomer/seal-pan space. Every deck has actual riser holes. Each near/medium cap has an open riser, a crossbar-supported tie pin, a hollow inverted cap and skirt slots. Rising vapour clears the riser lip, turns under the cap roof and discharges through the slots. The far LOD simplifies the skirt silhouette but retains open tray apertures and hollow risers.

A separate segmental downcomer serves each tray, alternating north-east/south-west/north-east. Its 50mm weir holds liquid on the outgoing deck. Upper downcomers terminate 40mm above the next tray, inside its 80mm inlet seal pan, so liquid must cross each deck rather than bypass all three through one shared external chamber. The lowest downcomer extends 100mm below the section into the chassis joint. Its exposed part includes a curved back wall, not just a hanging front plate.

The bottom deck has a distinct pickup/collector and an open flanged side-draw pipe. External level gauges each have separate lower-liquid and upper-vapour taps; they are not connected to one common vertical bypass. The manway neck and instrument nozzles have bores through the shell. The default manway cover is bolted shut; the review may hide it for inspection. The cover has a hinge pivot in the GLB but no working service animation is claimed.

## Column interface and limits

The mount datum is the lower flange plane. `column/process-section-v1` is an explicit proposed interface using the existing module-assembly API. A two-section test fixture mounts sections at 2.8m pitch, allowing the existing brief's 0.2m chassis spool between sections. Tests check all LOD bounds, marker rotations, mismatched interfaces and occupied sockets.

The fixture is a mechanical fit demonstration, not the finished column chassis. The host must collect the outgoing lower-stage liquid and distribute it onto the opposite inlet side of the section below. A repeated odd-numbered tray section does not automatically give correct alternating liquid flow across a joint. That host distribution geometry, reflux/reboiler circuits, access tower, installation UI, recipes, liquid simulation and operating animation remain future column work. No unsupported claim of full tower hydraulics or separation efficiency is made.

## Materials and review

Uses existing shared satin steel for plate shells/decks, fine-grained dark forged iron for cast caps and rivet bands, clean chemistry-green enamel on the upper collar, brass gauge frames and black instrument wiring. No new texture generation. The metal and paint contrast is intentional: a bare steel pressure shell is distinct from cast iron internals.

The closed operating shell is exported intact. Front and rear shell assemblies can be hidden in explanatory cutaways; cutaways are inspection views, not an operating open vessel. Three named tray groups retain editable geometry. Repeated cap tessellation and flange/rivet detail decrease across near/medium/far LODs within declared budgets. Counts, runtime surfaces, measured draw calls, source hashes and null unavailable token telemetry are recorded with the staged artifact.

Validation includes actual ray tests through all riser bores, outgoing downcomer cut-outs and receiving tray floors, plus envelope/UV/Weathering and analytical clearances. These are scoped rest-pose checks, not complete pressure-vessel design, every possible intersection or fluid dynamics. Visual review covers closed, reverse, manway, cutaway, top, internals, LODs and mechanical stacking. Author review only.

## Engineering references

- [Sulzer: bubble-cap trays](https://www.sulzer.com/en/shared/products/bubble-cap-trays): low liquid load and high turndown applications.
- [MTE: bubble/tunnel-cap trays](https://www.mte-process.com/mte-process-technology/column-trays/bubble_tunnel-cap-trays/): fixed riser, inverted cap, downward vapour path and liquid seal.

The dimensions and compact three-stage layout are game-scale interpretations, not a manufacturer's rated design.
