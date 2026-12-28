# Blending & Formulation connection review, before corrections

Archived findings. See the [revised model and follow-up renders](../model-review.md#revised-pipework-and-finishes) for the current geometry.

**Recommendation — correct the filling bay and tank connections before installation.** The external connection positions and animation can stay as built.

[Five service routes with the roofs removed](routes.png) · [Filling pumps](pump.png) · [Inside the rear hall](hall.png)

The diagnostic colours trace the modelled pipes. They do not represent recipe assignments. The renders hide selected walls, roofs, machinery and supports to expose the paths. The white exhaust duct at the edge of the overview connects to the inlet hood on the hidden drum. The production model and staged export are unchanged.

## Corrections in priority order

1. **Filling bay.** The orange discharge pipe passes through the [first tin and its rim](tin.png). The blue pipe intersects the [rear canopy post](post.png). Both pumps reach their intended filling heads and the two circuits remain separate. Carry both outlets on a short supported rack above the container path and turn inside the post. Use continuous bends or a reducing elbow at each change from 172 to 156 mm outside diameter. Inspect both pipes against the full moving container envelope, including the taller jugs.
2. **Rear hall.** [Both feeds reach the right vessel](hall.png). The cyan feed intersects its brass level gauge, and the left vessel has no service connection. Take the purple branch across the hall at high level with a drop to the left tank, keeping the door clear. Offset the cyan nozzle from the gauge. If the right tank needs supply and return, add a valved branch to the other vessel instead. The two exterior runs need additional rack support between the coupling and the bend by the filter.
3. **Mixer feed and containment.** The [blue inlet](intake.png) touches the curved vessel on only part of its rim. The centre of its end cap stops 22 mm short of the wall. Add a welded neck and flange aligned with the vessel radius. The [orange product line cuts about 26 mm into the containment curb](curb.png). Raise the crossing and add a shoe. Keep both pump inlets independent.
4. **Filtration.** The inlet hood, cyclone and cartridge housing are connected. The middle service ends in the low box under the cyclone. If it collects solids, give the box a visible airlock or receiver and give the filter bank a clean-air vent. A gas return should originate on the clean side of the filters. The current appearance leaves the purpose ambiguous.
5. **Premix delivery.** Both premix tanks tap the orange service and both discharge into its shared upper header. Each outlet rises from 0.75 m to 4.54 m. Show a small dosing pump on each branch if they are intended to meter into a pressurised line. The two visible pumps at the front are downstream on the filling circuits.

## Checks that passed

- The two core grades have five flanges at each of four positions. The largest recorded Blender offset across 40 paired faces is 0.003815 mm. The existing staged Godot test passed 160 transformed positions including the four map rotations.
- The individual mesh check traced 36 modelled pipe runs of at least 55 mm radius, including services and branches. The five through-lines remain separate at the interface. The hopper feed, pan screens and bagging conveyor meet their intended equipment. Open drops at the rotating pan and the clearance under its fixed scraper are intentional. The discharge under the [front mixer](discharge.png) reaches the vessel.
- The material audit read the staged GLB attributes and matched the Blender assignments to the Godot shader. All 71 opaque meshes have finite colours, metallic and roughness values in range. The remaining mesh is glazing, handled by the dedicated glass material.

## Material corrections

The painted drum body, green silo bands, pan and motor housings use `drumSkin`, `pineMix` and `faded`. The export currently assigns all three to family 0, which keeps the pigment and common weathering but skips the industrial surface detail maps. Use the painted steel family 7 for the green coatings and the painted shell, retaining family 5 for insulated jackets. Map `mixRoof` and its `duck` seams to sheet family 4 locally. No surface in this staged export uses family 4. Retain the existing brushed alloy, cast iron, masonry, concrete, wood and glass assignments. Verify the revised output at near zoom before promoting it. This inspection used Blender renders and the staged export, without a live lighting capture.
