# Compressors and cooling utilities — component decisions

This is a material and bounded geometry pass over four existing compressor candidates and the existing ungraded condenser/coolant-tank pair. It does not introduce a condenser ladder, new recipes or new technology requirements. The compressor JSON remains authoritative for footprints, ports and grade envelopes. All six assets are staged, pending appearance review.

## Material roles

| Assembly | Finish decision | Reason |
|---|---|---|
| G1 compressor | Dark ForgedIron; retain black enamel, brick, coping and brass | Cast/forged structural machinery should retain its early industrial identity. Enamel is a coating, not bare steel. |
| G2 motor/cylinder housings and receiver | Chemistry-green CleanEnamel on motor/cylinder housings, grey CoatedCabinet receiver; dark ferrous piping and frame; selected PolishedMetal shafts | Existing machine-paint surfaces remain coated. Reflectivity belongs on working shafts, not on every housing. |
| G2–G4 pads and slabs | FineConcrete | Foundations are concrete, not insulation or metallic sheet. Gauge/porcelain faces retain their source materials. |
| G3/G4 coolers and specified stainless parts | SatinSteel | Broad reflections distinguish process metal from painted casings. |
| Later filter sheet enclosures and fan cowls | SheetGrey | A rough sheet finish separates these from smoother pressure and working surfaces. |
| G3/G4 control and lube cabinets | CoatedCabinet | Opaque coating, distinct from unpainted sheet. |
| G3 selected frame/covers; G4 gearbox, frame and cooler end covers | CleanEnamel, chemistry forest green | Cleaner maintained TL3+ paint; G4 gearbox coating also restores the required visible chemistry-family colour. G3's specified red receiver and coloured safety details are retained. |
| Condenser process tube | SatinSteel | Retain the existing steel process circuit; no assumption that every condenser must use copper. |
| Coolant coils, bands and fittings | WorkingSteel | Clean machined/formed metal with restrained bright reflections. No invented titanium or chrome identity. |
| Cooling rack, legs, valve body and handwheel | ForgedIron | Dark load-bearing ferrous structure and cast valve hardware. |
| Coolant tank shell and lid | CoatedCabinet | Matte protective grey coating, with separate metal seams and fittings. |

No new texture sets were required. `cooling` is explicitly allowed for the four shared roles it uses. Legacy cooling utilities use the TL3 finish vocabulary for appearance only; their game research unlock is unchanged. UV scaling and reduced neutral weathering affect only faces reassigned by the finish policy. Compressor ledgers also verify that the material pass itself preserves geometry and transforms.

## Geometry corrections and boundaries

- G3/G4 volute centreline samples now use the shared chord-error helper. Teeth and hexagonal fasteners remain deliberately faceted.
- The condenser uses the existing reusable circular fillet helper instead of quadratic corners. Its short inlet rise is now two 45-degree transitions; this fits a 0.30 m centreline bend around the 0.255 m process tube without a pinched inner radius. Dock position and height are unchanged.
- Condenser support bars now meet the process tube underside. Their old tops stopped 22.5 mm short.
- The coolant helix uses enough samples to stay outside the process tube at all LODs. Medium/far LODs reduce turn count (5/4/2) instead of retaining five badly undersampled turns. The near tubing has eight cross-section sides rather than six. This is a deliberate detail simplification at distance.
- Compressor port positions and 8 × 6 m footprints are unchanged. G1 shaft and air outlet stay at 1.05 m. G2–G4 retain invisible electricity supply, east air outlet at 1.05 m, and south coolant dock at 0.65 m. Height ceilings remain 5 m for G1/G2 and 5.5 m for G3/G4.
- The cooling pair retains its 6 × 6 m footprints, gas inlet at 0.45 m and paired coolant tubes at 0.65 m. A paired visual dock still represents the existing single logical coolant connection.

## Remaining engineering limits

**The condenser is a visual prototype, not a functioning process design.** Its blanked condensate end, rising serpentine runs, small gap between cooling coil and process pipe, and tank return arrangement need a thermal/drainage/circulation design before working recipes. The companion tank is not a pump. Repainting cannot establish heat-transfer performance or make the high return circulate. A future functional revision should settle drainage, a bonded/jacketed heat-transfer path, coolant head/pump requirement, and actual supply/return connections together.

The compressor builders retain their analytical gear/stroke, drive alignment, pressure-ratio, nozzle endpoint and selected clearance checks. G2 reports 0.120 m minimum sampled air/water clearance; G3 0.327 m. These are bounded builder checks, not exhaustive mesh collision certification. All compressor models remain static: the G1 mechanism calculations do not constitute working runtime animation or a full swept-mesh test. No new animation is claimed.

## Engineering references

The source designs are interpreted rather than copied. Atlas Copco's [integral-gear description](https://www.atlascopco.com/en-au/compressors/customerbenefit/integralgear) supports the central bull gear/pinion architecture; it does not validate our miniature dimensions or operating estimates. Alfa Laval's [water-cooled condenser brochure](https://www.alfalaval.com/globalassets/documents/industries/refrigeration/shell-and-tube-water-cooled-condensers.pdf) distinguishes carbon-steel shells from copper/copper-nickel tubes and service-dependent stainless components. Its [AlfaNova description](https://www.alfalaval.com/en-fr/products/heat-transfer/plate-heat-exchangers/fusion-bonded-plate-heat-exchangers/) provides an all-stainless alternative when fluid compatibility warrants it. These establish that finish assignments should follow component/service roles; they do not establish a universal condenser alloy or certify this prototype.

## Category and concrete follow-up

Owner selected the chemical category colour: forest green. Compressor candidate specs and ladder now use chemistry. G1 keeps black enamel machinery and adds limited green beam/cylinder covers; later motor/gearbox covers receive more green. Purple remains limited to specified electronics details.

Concrete-only faces use the shared FineConcrete maps at 0.24 repeats/metre, independent of inherited UV scale or LOD. The game binds identified concrete materials to the same world-space projection, neutral albedo and no vertex tint. Brick, refractory, lagging and ambiguous legacy mixed Stone materials are deliberately excluded until separated by their component builders. Pipe concrete supports use the same binding. Blender mixed-face regression verifies brick UVs remain untouched.
