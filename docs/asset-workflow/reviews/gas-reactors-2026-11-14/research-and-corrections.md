# Gas Reactor G1–G3 concept preflight — 2026-11-14

Selected by owner. Three separate concepts proposed; paid generation/reference uploads pending. No Blender modelling or installation is authorised by this preflight.

Keep existing 6 × 6 m contracts: G1 TL3 / 7.2 m, G2 TL4 / 10.4 m, G3 TL4 / 11.6 m. The resolved concept prompts in `.asset-image/gas-reactors-2026-11-14/concepts/` govern this request; `original-briefs.json` preserves the previous component descriptions. Accepted changes must be propagated to canonical component briefs and validated before geometry. Ports and technology levels are unchanged; G2 retains its extra exhaust outlet.

## Primary engineering references

- [Metso sulfuric acid plant](https://www.metso.com/portfolio/sulfuric-acid-plant/): converter and heat-exchange context for G1. Closed maintenance hatch replaces the old continuous catalyst hopper/open flap. Heat adjacency becomes a receiver, not an unvented invented furnace.
- [Shell FCC technology](https://www.shell.com/business-customers/catalysts-technologies/licensed-technologies/refinery-technology/fluidised-catalytic-cracking.html): reactor/regenerator, cyclones, catalyst circulation. G2 deliberately abstracts already-vaporised feed to preserve the game contract; it is not a claim that every industrial FCC has this feed arrangement.
- [US CSB Superior Refinery investigation](https://www.csb.gov/assets/1/6/Husky_Superior_Refinery_Report_2022-12-23_%281%29.pdf): steam stripping before air regeneration. G2 gets a compact local water/steam utility; makeup, treatment and losses remain game abstractions. Separate steam, hydrocarbon product and regeneration air/flue circuits.
- [Topsoe ammonia synthesis solutions](https://www.topsoe.com/hubfs/DOWNLOADS/DOWNLOADS%20-%20Brochures/Brochure_Ammonia%20Synthesis%20Solutions.pdf): pressure converter and internal heat exchange context. G3 cold-wall annulus is internal, not a decorative external spiral.
- [Topsoe large ammonia plant](https://www.topsoe.com/hubfs/DOWNLOADS/DOWNLOADS%20-%20Div/MISC/HasTrafficHT1-20/topsoe_ammonia_4_start_up_worlds_largest_ammonia_plant.pdf): synthesis loop, cooling/separation/recycle. G3 separates at loop pressure before export let-down, uses recipe-dependent trim cooling and dedicated loop recycle rather than recycling high-pressure gas into low-pressure make-up suction.

These are game-asset design inferences from industrial arrangements, not pressure-vessel calculations or a certified plant design. Owner-requested half-height rails are a stylised visual convention.

## Reserved space / access

G2 blower moved west of ladder frame; two catalyst standpipes get separated lanes with full pipe diameter plus clearance. Northwest steam utility kept separate from west heat receiver. G3 compressor moved south and separator east to clear the raised foundation; cooler supports and low port pipes must be resolved explicitly in geometry. G3 head-service frame has 2.5 m minimum clear span and does not claim to extract the full 5.2 m basket within its 11.6 m height limit. Every ladder has a floor start, forward landing exit and continued path. Closed rest-pose concepts do not imply implemented animation.

## Budget

Exactly three medium-quality portrait 1024 × 1536 requests, one per grade, through the existing locked-model `tools/asset-image` wrapper. No retries or extra variants. Two inspected local reference images: Electrolyser G2 front and Heat Battery G3 front; both require consent to upload to OpenAI's image API. Request plan stores paths and hashes. Three wrapper dry runs pass without an API request.
