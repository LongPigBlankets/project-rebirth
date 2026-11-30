# Horizontal revision — mechanism and contract

The owner requested a horizontal main tank after viewing v1. REVISION-v2.md now governs the design. The original vertical brief and engineering notes remain as history.

Use an electric immersion-heater arrangement for this proposal. The previous jet-electrode mechanism depended on vertical internal circulation geometry; simply rotating its head and shell would not substantiate a functioning horizontal arrangement. Heater banks can be represented by enclosed terminal/flange assemblies with internal elements, retaining the same electricity-to-steam/hot-water gameplay purpose.

Primary manufacturer evidence: [Chromalox Steam Boiler Selection Guidelines, D-43–D-44](https://www.chromalox.com/-/media/Chromalox/Documents/Design-Guides/dg-packaged-systems-steam-boiler.pdf?hash=0408B641BA7287A85C0BC123FD205F68&la=en) identifies the CHS as a horizontal electric steam boiler and describes heater bundles and water-level controls. [Lattner's horizontal electric steam documentation index](https://www.lattner.com/default.asp?iID=GFJKLH) also lists immersion-heater components. These support the mechanism; the proposed dimensions are game-asset design choices, not manufacturer dimensions.

Preserve G1's east–west barrel axis, round west operator end, low saddle supports, supported raised west steam header, south water entry and north hot-water outlet. All exact fluid coordinates, footprint, worker assumption and buffer in g1-conventions-check.json are unchanged. No recipe, catalogue or installed asset changes are made by this revision.

Modelling checks: fit east heater terminal boxes and cabinet without blocking water entry, keep cabinet opening clear, reserve the temporary off-pad withdrawal direction for heater maintenance, validate saddle contact and header supports, and measure the north heat-exchanger/pipe clearance. Remove the obsolete sleeve moving group; a heater bank is static. Any pump/relief animation remains separately articulated. Enclosed terminals, controls and thin relief discharge replace the tall electrode crown/platform.
