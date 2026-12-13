# Gas Turbine G2 — pregeometry engineering/access review

2026-11-13. User approved the modernised G2 concept for modelling; TL5 remains unchanged. This review does not authorize installation or claim operating/structural certification.

## Status — conditional pregeometry pass

The compact single-shaft layout, closed collector, separated boiler banks and staged side-exit access are accepted for geometry authoring, subject to the specified final bypass tangent correction below. The coordinator/author may proceed with that deterministic routing correction. Actual saved geometry, all detail levels, supports, access, service reach and final appearance remain to be verified; this is not a model approval.

## Reviewed access coordinates

HRSG casing: X[-3.8,-1.2], Z[-1.6,.6], Y3..9.5. Hot riser: X[-3.65,-3.15], Z[.64,1.16], Y2.1..9.35. Circulation pipes at X−2.95/−2.70, Z.85, radius at most.065. Door bridges: X[-2.55,-1.65], Z[.6,1.4], floors3 and6; south-facing doors at X−2.1.

Three north-facing ladder flights have rung plane Z2.20 and outside climbing body centre Z2.42. Flight1 at X−1.15 runs0→3; flight2 at X−3.15 runs3→6; flight3 at X−1.15 runs6→9.4. Rungs stop below receiving floors and handholds extend1.10 above them. Side exits need genuine guard/toeplate openings spanning Z1.8..2.7 with parked gates clear of the walking/climbing envelope.

- Floor3: X[-3.65,-1.55], Z[1.35,2.70]. First side exit west to(-1.95,3,2.42), then walk behind the next flight to(-3.15,3,2.42).
- Floor6: X[-2.75,-.75], Z[1.35,2.70]. Second side exit east to(-2.35,6,2.42), then walk behind the next flight to(-1.15,6,2.42).
- Floor9.4: X[-3.65,-1.55], Z[.65,2.70]. Third side exit west to(-1.95,9.4,2.42), followed by a separately checked path to actual drum service targets.

Each intermediate door route branches through X−2.1 from the rear corridor to its bridge. Rail openings are required at the bridge/platform joins and door thresholds. Upper service reach must be established from actual south-facing handles/glasses; the platform alone does not establish access to a drum-crown valve. Platforms bear on the HRSG structural frame through cantilever beams and brackets, not on thin cladding. The initial ladder feet stay east of the fuel skid; all fuel/pipe/control envelopes still need checking there.

Intake box: X[.5,2.65], Z[-.7,.7], Y4.4..7.0. North-facing service door at X1.6, threshold4.4. Landing: X[.95,2.1], Z[-2.65,-.7], floor4.4. South-facing ladder at X2.5, planeZ−2.15, bodyZ−2.37, with westward side exit to(1.75,4.4,−2.37). Approach the actual door head-on at X1.6 after moving west away from its handle. Frame legs and landing supports must clear the low oil circuit and gearbox.

## Required mechanism/route proof

A compact single shaft runs at Y1.9 through a genuinely hollow centrebody/annular cold inlet to an enclosed reduction and separate Y1.05 output. Neutral shaft guarding ends behind the actual east docking face. No mesh grille remains at the west hot exhaust transition.

Trace the hot gas through a sealed diffuser, real diverter, HRSG inlet riser and downflow banks, cooled outlet, common stack and north export selector. The bypass also reaches that common stack. Model dampers/spindles/linkage in a stated rest pose and avoid an uncontrolled permanently open tee.

Trace three independent west bank entries. Fuel trains stay separate until their intended changeover/manifold. Feedwater runs through actual feed pumps, regulating/check valves and economiser into the drum. Natural circulation runs drum→external unheated downcomer→evaporator→riser→drum. Steam runs drum→hot-zone superheater→main stop/nonreturn group→south docking port; warm-up drain/blowdown terminate in contained collection. No performance figures or new gameplay goods are implied.

All circuits need actual normal nozzle terminations, supported bends and physical member contacts; named nearby components are insufficient. Verify bounds including flanges, cowl and bands. In the previously proposed stack position(-3.1,−2.25), radius.5 leaves.15m to the HRSG north face; the old.7m radius overlaps it.

## Audit ownership

The separate `tools/blender/gas_turbine_g2_access_audit.py` is in preparation. It will reopen each saved near/medium/far source, refresh transforms and inspect actual body/head/foot volumes, ground/control approaches, ladder starts and side exits, platform circulation, supports, shaft bores/guards and circuit connections. G1's helper and builder remain unchanged. No geometry has been approved by this provisional document.

## Compact machine and ground equipment — reviewed 2026-11-13

The 2.9m core occupies X[-1.25,1.65] at Y1.90/Z0, with radii.63/.70/.68 and flange radius at most.75. The annular inlet occupies X[1.65,2.20], radius.78, with centrebody bore.17 around shaft.09. High reduction X[2.20,2.85] and low reduction X[2.85,3.52] provide distinct bored1.90/1.05 axes; the output is guarded to port-back3.90. The starter is at(3.15,.75,-1.10). These corrected dimensions fit the8m envelope without borrowing the intake or docking length.

The short diffuser X[-1.70,-1.25] feeds a diverter X[-2.70,-1.70], Y[1.15,2.65], Z±.75. The hot riser, HRSG cooled outlet, bypass and common-stack collector need separately enclosed joins. In particular, a bypass centred atY2.40 cannot join an open shell beginning atY2.40: add a closed collector extending below the entire bore. Its final branch segment must meet a compatible normal nozzle, not end diagonally into an unmodified sidewall.

The horizontal drum extends X[-3.90,-1.10], axisY10.05/Z−.30, radius.55. South service targets atZ.80/Y10.25..10.65 are close to the standing-reach envelope from deck9.4/Z1.30; ensure actual grasp/read surfaces, not only component centres, satisfy it. Relief ends are at11.85. Endheads, bands and relief clearances remain within the12m/8×6 envelope.

The fuel train X[-3.55,-2], Z[1.3,2.7], height≤1.35 presents controls south atZ2.82/Y1.15 to stanceZ3.25. Feed pumps X[-.55,.45], Z[1.15,1.85], height≤1.4 present south controls atZ1.95/Y1.2 to(-.05,0,2.55). North oil console X[-.65,.6], Z[-2.4,-1.55], height≤1.55 presents controls to(0,0,-2.9). The cabinet X[1.65,2.65], Z[1.9,2.5], Y.2..2.2 presents controls to(2.15,0,3.05). These routes use actual ground, with individual pads rather than a blanket raised slab. First ladder approach(-1.15,0,3.20)→(-1.15,0,2.42) remains separate from the fuel train.

## Closed collector and tube banks — resolved design gate

The common collector is centred X−3.10/Z−2.25, outer/inner radii.52/.47, Y1.35..3.60 with a closed bottom; the full-bore stack begins at3.55. Bypass inletY1.90, cooled-gas inlet on the south atY2.78 and north exportY3.20 each have real bores and welded collars. The lower support portal meets the collector at1.35; upper stays connect to the HRSG frame.

**Required tangent correction:** a bend of radius.32 at(-2.40,1.90,-2.25) ends atX−2.72, inside the collector east faceX−2.58. Move the north-running bypass leg toX−2.00: start(-2.00,1.90,-.75), turn at(-2.00,1.90,-2.25), then run west to the collector. The last bend now endsX−2.32, leaving.26m of straight, normal nozzle entry. Retain the agreed tube radius.27 and proper tangent-ring geometry. The final source must reflect this correction.

Tube-bank envelopes are distinct: economiserY3.30..4.15 with headers3.40/4.00; evaporator4.60..8.55 with headers4.65/8.45; superheater8.80..9.25 with headers8.85/9.18. Drum steam enters the upper superheater header, travels through its bank and leaves the lower header to the main steam line. Feed return is outside the north wall atX−1.70/Z−1.72; south downcomer/riser retain separateX−2.95/−2.70 routes.

East HRSG legs move toZ.88, with inner face.815 separated from the reviewed nearby flange envelope. Drum endheads/bands remain withinX[-3.90,-1.10]; service targets present actual surfaces atZ≥.80,Y≥10.30. These answers resolve the earlier conceptual overlaps; final mesh inspection must still establish their implementation.
