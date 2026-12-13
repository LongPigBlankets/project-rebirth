# G3 anodising engineering review

**Final v11 verdict — ready for owner review.** All findings below are closed.

**Initial verdict — revise.** I traced the v3 geometry in `tools/blender/surface_treatment_g3_builder.py` against the six-station concept. The v3 export stopped at the style check. These observations come from source geometry.

| Issue | Evidence and correction |
|---|---|
| Critical — electrode short | In `cell_line`, the conductive rack saddle spans 0.280 to 0.384 m from the cell centre; the cathode rail on that side spans 0.3655 to 0.4205 m. They overlap by 18.5 mm at the same elevation. Move the positive contact inward and preserve clearance to the cathode rail, plate clamps and studs throughout immersion and lift. |
| Critical — gantry collision | In `lifting_station`, the east front knee passes through approximately (3.90, 5.63, 0.21) m. The travelling guide shares that z plane at 0.22 m and spans elevations 4.94–6.70 m. It strikes the diagonal before reaching the transfer cradle. The west portal uses the same geometry. Route the knees outside the full trolley and mast travel envelope. |
| Major — conductor through chiller | In `cabinet_and_bus` the two rectifier cable runs turn at x = −2.83 m and pass through the case of the condenser on the chiller skid. Bring their route to the busbars through a clear service corridor. |
| Major — rinse and desmut routes | In `services`, clean rinse discharge empties at x = −1.67 m inside the second process tank. The brief assigns that station to desmut. Deliver clean water to the drag-out/rinse trays and give the desmut cell a metered process feed. The dye feed also needs the specified mixing pot and stirrer. |

The two middle cells have separate chilled flow and return headers and immersed coils. The blower feeds the separate sparge main. The scrubber has an intake duct, clean-side fan, spray pump and blowdown line. Recheck the corrections in the exported working pose and in both Blender views.

## v6 re-review

**Revise the busbar support posts.** I inspected the v6 front and reverse Blender renders and traced the revised geometry against the v3 findings. The six cells, guided mast, dark red dye, scrubber, fan and chiller read clearly from these views.

- **Electrode short resolved.** The positive saddle ends 0.311 m from its cell centreline; the cathode rail begins at 0.3655 m, leaving 54.5 mm. The 0.637 m-wide work bar seats on the moved contacts.
- **Portal collision resolved.** Both longitudinal knees stay in the planes of the end posts. The front knee is at z = 0.79 m and the forward guide remains at z = 0.22 m through pickup and transfer.
- **Rectifier cable collision resolved.** Both feeds leave the cabinet roof and run clear of the chiller before approaching their respective bars.
- **Wet services resolved.** Clean water discharges over the tray at x = −2.20 m. The desmut cell has a separate acid branch; the fifth cell receives dye from a stirred vessel and motor-driven pump.
- **Remaining issue.** In `cabinet_and_bus`, the two steel `BusBracket` posts extend to y = 2.335 and 2.535 m, through the porcelain and the conductive bars at 2.24 and 2.44 m. Stop each post below its porcelain, seat it on a foot, and keep the upper and lower metal fastening hardware electrically separate.

## Final v11 verification

- The steel busbar posts now stop below the porcelain. The cap faces are separated by 161.5 mm of insulating material. The contact, cable, rinse and dye revisions above remain present.
- The two-level lift gearbox clears the continuous runway flange by 33.5 mm underneath and 45 mm beside it. At either cradle the wheel clears the end stop by 60 mm, the guide shoe clears the transverse header by 109 mm and the gearcase clears it by 80 mm. The portal knees stay outside the mast path.
- The bolted demister connects the packed column to the clean-side fan and exhaust. The parked work rack is aligned over the dye station. Both receiving cradles have pallet runners over their respective rollers.

I inspected the v11 front, reverse, mechanism and plan Blender renders. The Godot preview passed 36 contract, 1,029 candidate, 18 legibility and 33 ladder checks, and measured a 23% silhouette difference from G2. This review verifies the authored pose and the clearances calculated from the builder.
