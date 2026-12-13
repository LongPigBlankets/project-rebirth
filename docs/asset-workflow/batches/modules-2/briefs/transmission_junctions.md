# Component briefs: transmission_junctions

Rendered from `transmission_junctions.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Transmission G2 · Corner (`transmission_g2_corner`)

mechanical_transmission_corner · G2 · TL3 · power · module · footprint 3×3, up to 2.6 m

**Role.** 2-way guarded mechanical transmission corner matching installedG1 interface.

**Real machine.** Enclosed industrial right-angle bevel/distribution gearbox; radial shafts terminate inside central casing. Four-shaft cross uses enclosed distribution train, not intersecting solid through-axles.

**Why it is better than the rung below.** Art-only grade progression through bearing, guarding, lubrication and service improvements; no new efficiency or simulation values.

**Hero.** Actual central housing shell maximum extent1.32m; bolts and surrounding pipes excluded. Chamfered corners retain real clearance from the service deck.

**Tall element.** Lubrication reservoir to 2.6m

**Authoritative override.** Owner 2026-11-12: install all six. G3corner NO platform/stairs/mast. Correct G3cross raster to four radial arms; quadrant access must not obscure fourth shaft. Paid concepts complete, no extra image generation.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `shaft_west` | [0, 1] | west | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_south` | [1, 2] | south | two_way | mechanical | 1.05 m | ['mechanical_power'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Grounded supports | Carry casing and every radial bearing | Concrete foundation pads, iron skids and positively joined bearing feet; preserve open quadrant access | concrete, iron | Within X/Z±3m; clear approach from north |
| Central distribution housing | Enclosed bevel/distribution gear train joins the radial arm axes without intersecting full solid axles | Split bolted casing with finite radial shaft entries. Use actual housing sizes; strict growth cue requires25%, while tee/cross G3 also progress through era and accent count. No unsupported exposed gear kinematic claim. Actual casing maximum extent1.32m; G3 chamfered NEcorner must clear deck innercorner(.8,-.8). | iron, blue | Origin; shaft axesY1.05 |
| Radial shaft assemblies | Transmit between mechanical ports and enclosed central train | 2 independently grouped supported cores radius.08m, each from casing interface to coupling innerface2.90m. Bored bearing housings, guarded terminal shafts and edge half couplings. | iron | west; south |
| Physical guards and sleeves | Protect each rotating arm while leaving docking faces usable | Real perforated black iron guards with red upper crown panels; closed bearing interfaces and guard ends with shaft apertures. G3 silver static sleeves with four seated dark-red rings on WEST sleeve, retained eachLOD. | iron, blue | All radial arms between hub and coupling faces |
| Contained lubrication and controls | Reachable local servicing with closed visible feed and return paths | G2 elevated reservoir2.6m with ground fill pump, supported brass feed and contained return. G3 compact grounded sealed service unit, reachable analogue controls and black sensor cable tray. No unexplained floating tubes. Final routes: pressurised arm feed manifoldY.32; gravity bearing drains to hub collectorY.18; low scavenge pot at(1.15,-.65) and pump(1.45,-.65) drive return to remote unit. Pressurised feed/return may run belowdeck; G3 vents route aboveguardsY1.50 to supported hub-top separator(~1.79m maximum), draining internally without an external U-trap. | iron, brass, cable_black | G2 NE fill(1.8,-1.8), ground stance(1.8,-2.45), handles face north. G3corner ground accessible; tee/cross NE service quadrant |

**Paths.**
- shaft_west <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_south <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- Ground fill/service unit -> supported local feed -> bearings/casing -> contained local collection/return. Sensor cables connect actual housings to local controls.

**Paint.** painted: Power-industry dark red upper guard crowns and casing access panels; G3west four dark-red sleeve rings. Strict token coverage.; plain: Dark oiled ironG2; satin silver housing/sleevesG3; neutral ground supports.

**Accents.** Functional brass sight/fill hardware, black fill-control cable and warning assemblyG2.; G3 yellow safety/control protection, black sensor cables, instrument dials; tee/cross additional stacklight. Keep yellow at least1m from every mechanical port.

**Moves.** ShaftWest (Articulated rest pose; no authored animation claim); ShaftSouth (Articulated rest pose; no authored animation claim)

**States.** idle: Rest pose; running: Not animated in this asset installation; blocked: No authored state animation

**Differs from the rung below.** Enclosed central hero larger than the preceding rung; measured bounds required.; G2 adds three functional accent assemblies to legacyG1; G3 changesTL3 iron toTL4 satin silver and distinct sleeve form; tee/cross adds accessible service deck and fourth accent.

**Capital components.** moving_parts, frame, motor, concrete, piping

## Transmission G3 · Corner (`transmission_g3_corner`)

mechanical_transmission_corner · G3 · TL4 · power · module · footprint 3×3, up to 2.2 m

**Role.** 2-way guarded mechanical transmission corner matching installedG1 interface.

**Real machine.** Enclosed industrial right-angle bevel/distribution gearbox; radial shafts terminate inside central casing. Four-shaft cross uses enclosed distribution train, not intersecting solid through-axles.

**Why it is better than the rung below.** Art-only grade progression through bearing, guarding, lubrication and service improvements; no new efficiency or simulation values.

**Hero.** Actual central housing shell maximum extent1.68m; bolts and surrounding pipes excluded. Chamfered corners retain real clearance from the service deck.

**Tall element.** Ground instrument maximum envelope2.2m; actual controls1.2m, no mast.

**Authoritative override.** Owner 2026-11-12: install all six. G3corner NO platform/stairs/mast. Correct G3cross raster to four radial arms; quadrant access must not obscure fourth shaft. Paid concepts complete, no extra image generation.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `shaft_west` | [0, 1] | west | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_south` | [1, 2] | south | two_way | mechanical | 1.05 m | ['mechanical_power'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Grounded supports | Carry casing and every radial bearing | Concrete foundation pads, iron skids and positively joined bearing feet; preserve open quadrant access | concrete, iron | Within X/Z±3m; clear approach from north |
| Central distribution housing | Enclosed bevel/distribution gear train joins the radial arm axes without intersecting full solid axles | Split bolted casing with finite radial shaft entries. Use actual housing sizes; strict growth cue requires25%, while tee/cross G3 also progress through era and accent count. No unsupported exposed gear kinematic claim. Actual casing maximum extent1.68m; G3 chamfered NEcorner must clear deck innercorner(.8,-.8). | iron, blue, stainless | Origin; shaft axesY1.05 |
| Radial shaft assemblies | Transmit between mechanical ports and enclosed central train | 2 independently grouped supported cores radius.08m, each from casing interface to coupling innerface2.90m. Bored bearing housings, guarded terminal shafts and edge half couplings. | iron, stainless | west; south |
| Physical guards and sleeves | Protect each rotating arm while leaving docking faces usable | Real perforated black iron guards with red upper crown panels; closed bearing interfaces and guard ends with shaft apertures. G3 silver static sleeves with four seated dark-red rings on WEST sleeve, retained eachLOD. Provide actual gland opening through terminal guard crown for vertical bearingvent atlocalX2.50,Z.06, with at least.023m hole radius. | iron, blue, stainless | All radial arms between hub and coupling faces |
| Contained lubrication and controls | Reachable local servicing with closed visible feed and return paths | G2 elevated reservoir2.6m with ground fill pump, supported brass feed and contained return. G3 compact grounded sealed service unit, reachable analogue controls and black sensor cable tray. No unexplained floating tubes. Final routes: pressurised arm feed manifoldY.32; gravity bearing drains to hub collectorY.18; low scavenge pot at(1.15,-.65) and pump(1.45,-.65) drive return to remote unit. Pressurised feed/return may run belowdeck; G3 vents route aboveguardsY1.50 to supported hub-top separator(~1.79m maximum), draining internally without an external U-trap. | iron, stainless, cabinet_grey, cable_black, safety_yellow | Service unitcentre(2.15,-1.4), west-facing controlsY1.20 reached from groundstance(1.55,0,-1.4). No deck, stairs, mast or raised rails. |

**Paths.**
- shaft_west <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_south <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- Ground fill/service unit -> supported local feed -> bearings/casing -> contained local collection/return. Sensor cables connect actual housings to local controls.

**Paint.** painted: Power-industry dark red upper guard crowns and casing access panels; G3west four dark-red sleeve rings. Strict token coverage.; plain: Dark oiled ironG2; satin silver housing/sleevesG3; neutral ground supports. In-game contrast repair: retain satin-silver hero and sleeves; darker neutral grounded foundations/iron retain PBR texture and improve terrain separation without altering shared material maps. Final terrain-contrast finish: lower central casing belowY1.0m is dark iron; upper case/lid, machined collars and sleeves remain satin silver. Existing iron map at0.06shared linear colour and machine-base concrete at0.18shared; only family-local fresh maps change. Coplanar shell face splits assign finish without moving/removing boundary surfaces. Satin silver uses a family-local0.55linear albedo map retaining neutral hue, metal/roughness/normal properties; final terrain capture must meet0.10 contrast with margin.

**Accents.** Functional brass sight/fill hardware, black fill-control cable and warning assemblyG2.; G3 yellow safety/control protection, black sensor cables, instrument dials; tee/cross additional stacklight. Keep yellow at least1m from every mechanical port.

**Moves.** ShaftWest (Articulated rest pose; no authored animation claim); ShaftSouth (Articulated rest pose; no authored animation claim)

**States.** idle: Rest pose; running: Not animated in this asset installation; blocked: No authored state animation

**Differs from the rung below.** Enclosed central hero larger than the preceding rung; measured bounds required.; G2 adds three functional accent assemblies to legacyG1; G3 changesTL3 iron toTL4 satin silver and distinct sleeve form; tee/cross adds accessible service deck and fourth accent.

**Capital components.** moving_parts, frame, piping, electrical_components, durable_alloy, motor, compressor

## Transmission G2 · Tee (`transmission_g2_tee`)

mechanical_transmission_tee · G2 · TL3 · power · module · footprint 3×3, up to 2.6 m

**Role.** 3-way guarded mechanical transmission tee matching installedG1 interface.

**Real machine.** Enclosed industrial right-angle bevel/distribution gearbox; radial shafts terminate inside central casing. Four-shaft cross uses enclosed distribution train, not intersecting solid through-axles.

**Why it is better than the rung below.** Art-only grade progression through bearing, guarding, lubrication and service improvements; no new efficiency or simulation values.

**Hero.** Actual central housing shell maximum extent1.32m; bolts and surrounding pipes excluded. Chamfered corners retain real clearance from the service deck.

**Tall element.** Lubrication reservoir to 2.6m

**Authoritative override.** Owner 2026-11-12: install all six. G3corner NO platform/stairs/mast. Correct G3cross raster to four radial arms; quadrant access must not obscure fourth shaft. Paid concepts complete, no extra image generation.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `shaft_west` | [0, 1] | west | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_east` | [2, 1] | east | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_south` | [1, 2] | south | two_way | mechanical | 1.05 m | ['mechanical_power'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Grounded supports | Carry casing and every radial bearing | Concrete foundation pads, iron skids and positively joined bearing feet; preserve open quadrant access | concrete, iron | Within X/Z±3m; clear approach from north |
| Central distribution housing | Enclosed bevel/distribution gear train joins the radial arm axes without intersecting full solid axles | Split bolted casing with finite radial shaft entries. Use actual housing sizes; strict growth cue requires25%, while tee/cross G3 also progress through era and accent count. No unsupported exposed gear kinematic claim. Actual casing maximum extent1.32m; G3 chamfered NEcorner must clear deck innercorner(.8,-.8). | iron, blue | Origin; shaft axesY1.05 |
| Radial shaft assemblies | Transmit between mechanical ports and enclosed central train | 3 independently grouped supported cores radius.08m, each from casing interface to coupling innerface2.90m. Bored bearing housings, guarded terminal shafts and edge half couplings. | iron | west; east; south |
| Physical guards and sleeves | Protect each rotating arm while leaving docking faces usable | Real perforated black iron guards with red upper crown panels; closed bearing interfaces and guard ends with shaft apertures. G3 silver static sleeves with four seated dark-red rings on WEST sleeve, retained eachLOD. | iron, blue | All radial arms between hub and coupling faces |
| Contained lubrication and controls | Reachable local servicing with closed visible feed and return paths | G2 elevated reservoir2.6m with ground fill pump, supported brass feed and contained return. G3 compact grounded sealed service unit, reachable analogue controls and black sensor cable tray. No unexplained floating tubes. Final routes: pressurised arm feed manifoldY.32; gravity bearing drains to hub collectorY.18; low scavenge pot at(1.15,-.65) and pump(1.45,-.65) drive return to remote unit. Pressurised feed/return may run belowdeck; G3 vents route aboveguardsY1.50 to supported hub-top separator(~1.79m maximum), draining internally without an external U-trap. | iron, brass, cable_black | G2 NE fill(1.8,-1.8), ground stance(1.8,-2.45), handles face north. G3corner ground accessible; tee/cross NE service quadrant |

**Paths.**
- shaft_west <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_east <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_south <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- Ground fill/service unit -> supported local feed -> bearings/casing -> contained local collection/return. Sensor cables connect actual housings to local controls.

**Paint.** painted: Power-industry dark red upper guard crowns and casing access panels; G3west four dark-red sleeve rings. Strict token coverage.; plain: Dark oiled ironG2; satin silver housing/sleevesG3; neutral ground supports.

**Accents.** Functional brass sight/fill hardware, black fill-control cable and warning assemblyG2.; G3 yellow safety/control protection, black sensor cables, instrument dials; tee/cross additional stacklight. Keep yellow at least1m from every mechanical port.

**Moves.** ShaftWest (Articulated rest pose; no authored animation claim); ShaftEast (Articulated rest pose; no authored animation claim); ShaftSouth (Articulated rest pose; no authored animation claim)

**States.** idle: Rest pose; running: Not animated in this asset installation; blocked: No authored state animation

**Differs from the rung below.** Enclosed central hero larger than the preceding rung; measured bounds required.; G2 adds three functional accent assemblies to legacyG1; G3 changesTL3 iron toTL4 satin silver and distinct sleeve form; tee/cross adds accessible service deck and fourth accent.

**Capital components.** moving_parts, frame, motor, concrete, piping

## Transmission G3 · Tee (`transmission_g3_tee`)

mechanical_transmission_tee · G3 · TL4 · power · module · footprint 3×3, up to 3.2 m

**Role.** 3-way guarded mechanical transmission tee matching installedG1 interface.

**Real machine.** Enclosed industrial right-angle bevel/distribution gearbox; radial shafts terminate inside central casing. Four-shaft cross uses enclosed distribution train, not intersecting solid through-axles.

**Why it is better than the rung below.** Art-only grade progression through bearing, guarding, lubrication and service improvements; no new efficiency or simulation values.

**Hero.** Actual central housing shell maximum extent1.62m; bolts and surrounding pipes excluded. Chamfered corners retain real clearance from the service deck.

**Tall element.** Beacon mast maximum3.2m; controls1.70m above ground,1.25m above deck.

**Authoritative override.** Owner 2026-11-12: install all six. G3corner NO platform/stairs/mast. Correct G3cross raster to four radial arms; quadrant access must not obscure fourth shaft. Paid concepts complete, no extra image generation.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `shaft_west` | [0, 1] | west | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_east` | [2, 1] | east | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_south` | [1, 2] | south | two_way | mechanical | 1.05 m | ['mechanical_power'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Grounded supports | Carry casing and every radial bearing | Concrete foundation pads, iron skids and positively joined bearing feet; preserve open quadrant access | concrete, iron | Within X/Z±3m; clear approach from north |
| Central distribution housing | Enclosed bevel/distribution gear train joins the radial arm axes without intersecting full solid axles | Split bolted casing with finite radial shaft entries. Use actual housing sizes; strict growth cue requires25%, while tee/cross G3 also progress through era and accent count. No unsupported exposed gear kinematic claim. Actual casing maximum extent1.62m; G3 chamfered NEcorner must clear deck innercorner(.8,-.8). | iron, blue, stainless | Origin; shaft axesY1.05 |
| Radial shaft assemblies | Transmit between mechanical ports and enclosed central train | 3 independently grouped supported cores radius.08m, each from casing interface to coupling innerface2.90m. Bored bearing housings, guarded terminal shafts and edge half couplings. | iron, stainless | west; east; south |
| Physical guards and sleeves | Protect each rotating arm while leaving docking faces usable | Real perforated black iron guards with red upper crown panels; closed bearing interfaces and guard ends with shaft apertures. G3 silver static sleeves with four seated dark-red rings on WEST sleeve, retained eachLOD. Provide actual gland opening through terminal guard crown for vertical bearingvent atlocalX2.50,Z.06, with at least.023m hole radius. | iron, blue, stainless | All radial arms between hub and coupling faces |
| Contained lubrication and controls | Reachable local servicing with closed visible feed and return paths | G2 elevated reservoir2.6m with ground fill pump, supported brass feed and contained return. G3 compact grounded sealed service unit, reachable analogue controls and black sensor cable tray. No unexplained floating tubes. Final routes: pressurised arm feed manifoldY.32; gravity bearing drains to hub collectorY.18; low scavenge pot at(1.15,-.65) and pump(1.45,-.65) drive return to remote unit. Pressurised feed/return may run belowdeck; G3 vents route aboveguardsY1.50 to supported hub-top separator(~1.79m maximum), draining internally without an external U-trap. | iron, stainless, cabinet_grey, cable_black, safety_yellow | Grounded serviceunit centreX2.53,Z-1.4,width.62,maxX2.84. WestcontrolfaceX2.19,Y1.70 reached from deckstance(1.75,.45,-1.4) above railtop1.55; stackmastX2.55,Z-1.85. Routine fill/isolation/reset at1.65–1.75; lowpump is nonroutineenclosure. Low collection requires a real scavenge pump for any uphill return. |
| Service deck and instrument mast | Reach controls without crossing shafts | Deck top.45m; three.15m risers with.30m goings, actual tread/stringer/post contact; yellow rails/toeboards and minimum.8m clear aisle; reachable control handlesY1.5–1.75; stack lighttop3.2m. | iron, safety_yellow, blue, cable_black, beacon_green, beacon_amber, beacon_red | DeckX[.8,2.05],Z[-2.05,-.8]. StairsX1.425,Z-2.8/-2.5/-2.2 toward south onto deck. Controls accessible from stance(1.25,.45,-1.25). Mast outside stair/landing, deck-casing corners have actual clearance. |

**Paths.**
- shaft_west <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_east <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_south <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- Ground fill/service unit -> supported local feed -> bearings/casing -> contained local collection/return. Sensor cables connect actual housings to local controls.

**Paint.** painted: Power-industry dark red upper guard crowns and casing access panels; G3west four dark-red sleeve rings. Strict token coverage.; plain: Dark oiled ironG2; satin silver housing/sleevesG3; neutral ground supports. In-game contrast repair: retain satin-silver hero and sleeves; darker neutral grounded foundations/iron retain PBR texture and improve terrain separation without altering shared material maps. Final terrain-contrast finish: lower central casing belowY1.0m is dark iron; upper case/lid, machined collars and sleeves remain satin silver. Existing iron map at0.06shared linear colour and machine-base concrete at0.18shared; only family-local fresh maps change. Coplanar shell face splits assign finish without moving/removing boundary surfaces. Satin silver uses a family-local0.55linear albedo map retaining neutral hue, metal/roughness/normal properties; final terrain capture must meet0.10 contrast with margin.

**Accents.** Functional brass sight/fill hardware, black fill-control cable and warning assemblyG2.; G3 yellow safety/control protection, black sensor cables, instrument dials; tee/cross additional stacklight. Keep yellow at least1m from every mechanical port.

**Moves.** ShaftWest (Articulated rest pose; no authored animation claim); ShaftEast (Articulated rest pose; no authored animation claim); ShaftSouth (Articulated rest pose; no authored animation claim)

**States.** idle: Rest pose; running: Not animated in this asset installation; blocked: No authored state animation

**Differs from the rung below.** Enclosed central hero larger than the preceding rung; measured bounds required.; G2 adds three functional accent assemblies to legacyG1; G3 changesTL3 iron toTL4 satin silver and distinct sleeve form; tee/cross adds accessible service deck and fourth accent.

**Capital components.** moving_parts, frame, piping, electrical_components, durable_alloy, motor, compressor

## Transmission G2 · Cross (`transmission_g2_cross`)

mechanical_transmission_cross · G2 · TL3 · power · module · footprint 3×3, up to 2.6 m

**Role.** 4-way guarded mechanical transmission cross matching installedG1 interface.

**Real machine.** Enclosed industrial right-angle bevel/distribution gearbox; radial shafts terminate inside central casing. Four-shaft cross uses enclosed distribution train, not intersecting solid through-axles.

**Why it is better than the rung below.** Art-only grade progression through bearing, guarding, lubrication and service improvements; no new efficiency or simulation values.

**Hero.** Actual central housing shell maximum extent1.48m; bolts and surrounding pipes excluded. Chamfered corners retain real clearance from the service deck.

**Tall element.** Lubrication reservoir to 2.6m

**Authoritative override.** Owner 2026-11-12: install all six. G3corner NO platform/stairs/mast. Correct G3cross raster to four radial arms; quadrant access must not obscure fourth shaft. Paid concepts complete, no extra image generation.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `shaft_west` | [0, 1] | west | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_east` | [2, 1] | east | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_north` | [1, 0] | north | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_south` | [1, 2] | south | two_way | mechanical | 1.05 m | ['mechanical_power'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Grounded supports | Carry casing and every radial bearing | Concrete foundation pads, iron skids and positively joined bearing feet; preserve open quadrant access | concrete, iron | Within X/Z±3m; clear approach from north |
| Central distribution housing | Enclosed bevel/distribution gear train joins the radial arm axes without intersecting full solid axles | Split bolted casing with finite radial shaft entries. Use actual housing sizes; strict growth cue requires25%, while tee/cross G3 also progress through era and accent count. No unsupported exposed gear kinematic claim. Actual casing maximum extent1.48m; G3 chamfered NEcorner must clear deck innercorner(.8,-.8). | iron, blue | Origin; shaft axesY1.05 |
| Radial shaft assemblies | Transmit between mechanical ports and enclosed central train | 4 independently grouped supported cores radius.08m, each from casing interface to coupling innerface2.90m. Bored bearing housings, guarded terminal shafts and edge half couplings. | iron | west; east; north; south |
| Physical guards and sleeves | Protect each rotating arm while leaving docking faces usable | Real perforated black iron guards with red upper crown panels; closed bearing interfaces and guard ends with shaft apertures. G3 silver static sleeves with four seated dark-red rings on WEST sleeve, retained eachLOD. | iron, blue | All radial arms between hub and coupling faces |
| Contained lubrication and controls | Reachable local servicing with closed visible feed and return paths | G2 elevated reservoir2.6m with ground fill pump, supported brass feed and contained return. G3 compact grounded sealed service unit, reachable analogue controls and black sensor cable tray. No unexplained floating tubes. Final routes: pressurised arm feed manifoldY.32; gravity bearing drains to hub collectorY.18; low scavenge pot at(1.15,-.65) and pump(1.45,-.65) drive return to remote unit. Pressurised feed/return may run belowdeck; G3 vents route aboveguardsY1.50 to supported hub-top separator(~1.79m maximum), draining internally without an external U-trap. | iron, brass, cable_black | G2 NE fill(1.8,-1.8), ground stance(1.8,-2.45), handles face north. G3corner ground accessible; tee/cross NE service quadrant |

**Paths.**
- shaft_west <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_east <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_north <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_south <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- Ground fill/service unit -> supported local feed -> bearings/casing -> contained local collection/return. Sensor cables connect actual housings to local controls.

**Paint.** painted: Power-industry dark red upper guard crowns and casing access panels; G3west four dark-red sleeve rings. Strict token coverage.; plain: Dark oiled ironG2; satin silver housing/sleevesG3; neutral ground supports.

**Accents.** Functional brass sight/fill hardware, black fill-control cable and warning assemblyG2.; G3 yellow safety/control protection, black sensor cables, instrument dials; tee/cross additional stacklight. Keep yellow at least1m from every mechanical port.

**Moves.** ShaftWest (Articulated rest pose; no authored animation claim); ShaftEast (Articulated rest pose; no authored animation claim); ShaftNorth (Articulated rest pose; no authored animation claim); ShaftSouth (Articulated rest pose; no authored animation claim)

**States.** idle: Rest pose; running: Not animated in this asset installation; blocked: No authored state animation

**Differs from the rung below.** Enclosed central hero larger than the preceding rung; measured bounds required.; G2 adds three functional accent assemblies to legacyG1; G3 changesTL3 iron toTL4 satin silver and distinct sleeve form; tee/cross adds accessible service deck and fourth accent.

**Capital components.** moving_parts, frame, motor, concrete, piping

## Transmission G3 · Cross (`transmission_g3_cross`)

mechanical_transmission_cross · G3 · TL4 · power · module · footprint 3×3, up to 3.2 m

**Role.** 4-way guarded mechanical transmission cross matching installedG1 interface.

**Real machine.** Enclosed industrial right-angle bevel/distribution gearbox; radial shafts terminate inside central casing. Four-shaft cross uses enclosed distribution train, not intersecting solid through-axles.

**Why it is better than the rung below.** Art-only grade progression through bearing, guarding, lubrication and service improvements; no new efficiency or simulation values.

**Hero.** Actual central housing shell maximum extent1.76m; bolts and surrounding pipes excluded. Chamfered corners retain real clearance from the service deck.

**Tall element.** Beacon mast maximum3.2m; controls1.70m above ground,1.25m above deck.

**Authoritative override.** Owner 2026-11-12: install all six. G3corner NO platform/stairs/mast. Correct G3cross raster to four radial arms; quadrant access must not obscure fourth shaft. Paid concepts complete, no extra image generation.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `shaft_west` | [0, 1] | west | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_east` | [2, 1] | east | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_north` | [1, 0] | north | two_way | mechanical | 1.05 m | ['mechanical_power'] |
| `shaft_south` | [1, 2] | south | two_way | mechanical | 1.05 m | ['mechanical_power'] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Grounded supports | Carry casing and every radial bearing | Concrete foundation pads, iron skids and positively joined bearing feet; preserve open quadrant access NEcasefoot moved toX.64/Z-.64,size.20m, leaving at least.06m horizontal deck clearance. Shell/lid/bottomNEchamfer.32m. | concrete, iron | Within X/Z±3m; clear approach from north |
| Central distribution housing | Enclosed bevel/distribution gear train joins the radial arm axes without intersecting full solid axles | Split bolted casing with finite radial shaft entries. Use actual housing sizes; strict growth cue requires25%, while tee/cross G3 also progress through era and accent count. No unsupported exposed gear kinematic claim. Actual casing maximum extent1.76m; G3 chamfered NEcorner must clear deck innercorner(.8,-.8). | iron, blue, stainless | Origin; shaft axesY1.05 |
| Radial shaft assemblies | Transmit between mechanical ports and enclosed central train | 4 independently grouped supported cores radius.08m, each from casing interface to coupling innerface2.90m. Bored bearing housings, guarded terminal shafts and edge half couplings. | iron, stainless | west; east; north; south |
| Physical guards and sleeves | Protect each rotating arm while leaving docking faces usable | Real perforated black iron guards with red upper crown panels; closed bearing interfaces and guard ends with shaft apertures. G3 silver static sleeves with four seated dark-red rings on WEST sleeve, retained eachLOD. Provide actual gland opening through terminal guard crown for vertical bearingvent atlocalX2.50,Z.06, with at least.023m hole radius. | iron, blue, stainless | All radial arms between hub and coupling faces |
| Contained lubrication and controls | Reachable local servicing with closed visible feed and return paths | G2 elevated reservoir2.6m with ground fill pump, supported brass feed and contained return. G3 compact grounded sealed service unit, reachable analogue controls and black sensor cable tray. No unexplained floating tubes. Final routes: pressurised arm feed manifoldY.32; gravity bearing drains to hub collectorY.18; low scavenge pot at(1.15,-.65) and pump(1.45,-.65) drive return to remote unit. Pressurised feed/return may run belowdeck; G3 vents route aboveguardsY1.50 to supported hub-top separator(~1.79m maximum), draining internally without an external U-trap. | iron, stainless, cabinet_grey, cable_black, safety_yellow | Grounded serviceunit centreX2.53,Z-1.4,width.62,maxX2.84. WestcontrolfaceX2.19,Y1.70 reached from deckstance(1.75,.45,-1.4) above railtop1.55; stackmastX2.55,Z-1.85. Routine fill/isolation/reset at1.65–1.75; lowpump is nonroutineenclosure. Low collection requires a real scavenge pump for any uphill return. |
| Service deck and instrument mast | Reach controls without crossing shafts | Deck top.45m; three.15m risers with.30m goings, actual tread/stringer/post contact; yellow rails/toeboards and minimum.8m clear aisle; reachable control handlesY1.5–1.75; stack lighttop3.2m. | iron, safety_yellow, blue, cable_black, beacon_green, beacon_amber, beacon_red | DeckX[.8,2.05],Z[-2.05,-.8]. StairsX1.425,Z-2.8/-2.5/-2.2 toward south onto deck. Controls accessible from stance(1.25,.45,-1.25). Mast outside stair/landing, deck-casing corners have actual clearance. |

**Paths.**
- shaft_west <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_east <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_north <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- shaft_south <-> supported radial core <-> central enclosed distribution train <-> all other listed shaft ports
- Ground fill/service unit -> supported local feed -> bearings/casing -> contained local collection/return. Sensor cables connect actual housings to local controls.

**Paint.** painted: Power-industry dark red upper guard crowns and casing access panels; G3west four dark-red sleeve rings. Strict token coverage.; plain: Dark oiled ironG2; satin silver housing/sleevesG3; neutral ground supports. In-game contrast repair: retain satin-silver hero and sleeves; darker neutral grounded foundations/iron retain PBR texture and improve terrain separation without altering shared material maps. Final terrain-contrast finish: lower central casing belowY1.0m is dark iron; upper case/lid, machined collars and sleeves remain satin silver. Existing iron map at0.06shared linear colour and machine-base concrete at0.18shared; only family-local fresh maps change. Coplanar shell face splits assign finish without moving/removing boundary surfaces. Satin silver uses a family-local0.55linear albedo map retaining neutral hue, metal/roughness/normal properties; final terrain capture must meet0.10 contrast with margin.

**Accents.** Functional brass sight/fill hardware, black fill-control cable and warning assemblyG2.; G3 yellow safety/control protection, black sensor cables, instrument dials; tee/cross additional stacklight. Keep yellow at least1m from every mechanical port.

**Moves.** ShaftWest (Articulated rest pose; no authored animation claim); ShaftEast (Articulated rest pose; no authored animation claim); ShaftNorth (Articulated rest pose; no authored animation claim); ShaftSouth (Articulated rest pose; no authored animation claim)

**States.** idle: Rest pose; running: Not animated in this asset installation; blocked: No authored state animation

**Differs from the rung below.** Enclosed central hero larger than the preceding rung; measured bounds required.; G2 adds three functional accent assemblies to legacyG1; G3 changesTL3 iron toTL4 satin silver and distinct sleeve form; tee/cross adds accessible service deck and fourth accent.

**Capital components.** moving_parts, frame, piping, electrical_components, durable_alloy, motor, compressor
