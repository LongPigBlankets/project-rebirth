# Casting G1 finish review

The current asset already provides three hollow tapered moulds, a refractory-lined receiving tundish, one travelling press, a geared transfer jib and the south roller outlet. The casting sequence is retained; the press rails and crane envelope now provide a clear overhead extraction route. Pressing newly cast material is an existing game abstraction; this revision does not certify a cooling or solidification sequence.

## Component finishes

- **ForgedIron:** mould bodies/ribs, cast machinery, crane, chain and structural hardware. This is the same shared dark early-technology iron used by machining and carbon G1.
- **WorkingSteel:** output/contact rollers, traverse rails, lead screw, ram guides, press screw and platen. Highlights identify the worked surfaces without making all early machinery chrome.
- **FineConcrete:** footing blocks, crane raft and ballast only. These previously reused the refractory material. The molten-metal lining, ceramic stoppers and inlet lining retain their separate hot-face material.
- **Retained:** early metallurgy-blue paint, black mould coating and the opaque emissive hot-metal surfaces. Their UVs/weathering are protected by the scoped assignment guards.

No new texture family, process connection, power source, recipe or animation group is introduced. The original finish-only revision retained geometry. This subsequent owner-requested clearance repair raises the hoist by 0.35 m, widens the rail opening, shifts the traverse screw to the rear and constrains the open grab. Triangle and material counts remain unchanged. Runtime tests still exercise all three mould slots, phase interpolation, crane pickup, blocked/pause states, reconstructed saved progress and the supported Cooling handoff corridor.

The material split increases total assembled surfaces from 18 to 22. The appearance preview uses an explicit 22-surface study flag; the production test remains capped at 18. Triangle limits are unchanged. Visible draw cost is measured in the review manifest. This is a staged owner-review candidate, not a live installation.

The animation clip samples the actual Godot model through all three slots. Cooling is disconnected in the isolated clip, so the bar stays on the module's roller bed. A sampled runtime pose also drives both Blender comparison renders; this avoids rendering hidden hot groups or the unposed crane as if they were operational geometry.

## Slower crane timing

Appearance approved on 2026-09-28. Pickup, lift, loaded travel and lowering now occupy 48% of saved recipe progress (35–83%), instead of one of twelve equal phases. This gives the crane 5.76 times longer while retaining smooth easing and the same overall recipe duration. Tests sample the new phase boundaries, bound loaded-bar speed, check segment continuity, and retain pause/save reconstruction. The review clip retains its original 24 fps and four seconds per batch.

## Cable/frame repair

The prior path crossed the fixed front rail, and simply raising the loaded transfer exposed that the long billet could not rise through the original narrow rail opening. The rails now sit at z = −0.72 / +1.20 m; the traverse screw is behind them at z = −0.88 m. The hoist is 0.35 m taller, still below the 4 m contract, and carries the billet at y = 2.55 m. The press parks before the grab approaches. The open tong span is reduced to clear the parked crosshead at the rightmost mould.

A regression check reproduces the old intersections, then checks actual exported mesh triangles against 601 actual runtime poses per mould, for all three moulds and LODs. It tests the chain against fixed machinery and the complete press, and the grab/billet against the press and elevated frame; intended low mould/roller contact is excluded. Dense samples do not constitute continuous swept-volume certification.
