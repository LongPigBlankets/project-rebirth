# Carbon source review

## G1: existing hand-operated preparation and feeding

The live model is `carbon_grinder`, not the older `carbon_feeder.glb` fallback. It has a low receiving tray, inclined loading screw, riveted storage hopper, grinder and enclosed short delivery screw. Two reachable hand cranks drive the loader and grinder/feed train; current worker-state animation already selects these mechanisms and counter-rotates the paired gears.

The 3×3 tile / 6×6 m site is retained. North bulk supply stays on tile [1,0] at 0.8 m; south carbon output stays on [1,2] at 1.2 m. The owner requested an upward vat extension after the initial material review. The rim rises from 3.35 m to 4.20 m; the raised transfer hood fits a 4.8 m envelope. The loader trestle rises to meet the steeper screw casing. Foundation, grinder, lower outlet and both ports remain fixed. Larger coal lumps fit within the inner vat wall. The receiving tray is a manually loaded receptacle; its nominal marker is not a certified enclosed chute joint.

Dark forged/cast iron is appropriate for the riveted hopper, supports, gear cases and handwheel rims. Working steel is confined to shaft surfaces and the recessed terminal screw. Warm brick piers, coal fragments and wooden grips retain their authored textures and weathering. There is no concrete foundation in this G1, so brick is not relabelled as concrete. No new texture set or blanket material substitution is required. The generic scene material factory resolves the two shared finish tokens without reapplying the old grunge maps.

## G2: Pure Carbon Source — now built as an appearance candidate

The existing JSON is scoped in `g2-authoritative-brief.json`. It describes an electric mill/classifier, filtered gas circulation, product silo, pressure transmitter and nitrogen system in the same 6×6 m footprint, up to 8.2 m. The new builder is `tools/blender/pure_carbon_builder.py`. See [G2 engineering decisions](../carbon-g2/ENGINEERING.md) for resolved flow, supports, utility ports and limits.

The following findings informed G2:

- **Product:** keep the gameplay name Pure Carbon, but do not imply a grinder removes ash or creates battery-grade graphite from raw coal. The feed specification or a separate purification process must provide the required chemistry. Hosokawa's battery process diagram explicitly separates milling/rounding from purification and later coating. [Manufacturer process brochure](https://www.hosokawa-alpine.com/fileadmin/user_upload/content/Mechanische_Verfahrenstechnik/Applikationen/C/AEM_Metall/0233-EN-2022-09_Batteries.pdf).
- **Material movement:** the 0.8 m north intake cannot gravity-feed an elevated bin/mill. Include a supported enclosed elevator or inclined powered screw, then trace the classifier-to-filter/product-silo return path. Do not draw material travelling uphill without a drive or pressure supply.
- **Utilities:** the current brief promises only two ports but also requires electricity, heated drying sweep and nitrogen. Preserve the two material docks; explicitly define any new utility connection or replenishable source before calling it a functional drop-in upgrade. A bottle rack is not an unlimited nitrogen source.
- **Delivery:** dense-phase injection is a valid carbon-handling mechanism, but the pressure boundary, isolation valve, carrier supply and receiver/vent route must agree with the existing south 1.2 m carbon interface. The current open/ambient receiver must not simply be treated as a pressure vessel. [Schenck Process iron and steel conveying systems](https://www.schenckprocess.com/data/en/files/220/bvp2098gb.pdf).
- **Upgrade height:** footprint and two dock positions can be retained, but 8.2 m is higher than the existing G1. Document the headroom requirement and reject a blocked upgrade without modifying the installed plant.
- **Moving parts:** the authored geometry and runtime operation need separate acceptance. Only externally visible moving parts should need exported groups; enclosed mill/classifier machinery does not require decorative exposed mechanisms or unsupported parts.

Suggested material progression: retain the dark iron language at G1; at G2 use metallurgy-blue painted housings in controlled areas, satin steel process vessels, rougher sheet-metal enclosures, darker alloy drive housings and the established concrete base. Engineering roles decide which finish goes where. G1 appearance was approved by the owner; G2 is now the active review.

These are scoped engineering findings, not a change to live recipes, a pressure-system certification or an all-pairs motion proof. The source guards and runtime tests validate the existing G1 contract; complete swept collision testing remains outside this material pass.

## Coal flow and dust presentation

Twenty irregular coal instances fall from the loading hood or draw down toward the hopper centre. Thirty-six translucent grey puffs drift upward and radially outward. Both are bounded MultiMeshes sampled from the existing production progress; no timers, per-frame model processing, goods creation or changes to production rate. Inactive/unoccupied machinery hides the effect; unchanged progress holds the exact pose during pause. Cosmetic dust does not implement pollution accounting or dust physics. Effects cull beyond 55 m and do not cast shadows.
