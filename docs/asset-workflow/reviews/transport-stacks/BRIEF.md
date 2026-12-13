# Shared transport stacks

Owner-approved height datum: 0.8m, 2.8m, 4.8m and 6.8m, exactly 2m between adjacent slots. A maximum of four independent routes may occupy the rack. The height is the carrying plane for a conveyor and the centreline for a pipe. A paired flat belt is one route, not two; no paired trough. Sparse occupancy must preserve the original slot indices.

Build six straight, 4m-long mixed examples from the accepted conveyor decks and installed G2/G4 pipe sections. Reuse their finishes, directional indicators, G3/G4 trough covers and G4 triangular pipe collars. Do not rescale belts, pipes or motors. Replace independent trestles with one common four-post rack sized for the widest route. Reserve 2×4m for single routes or 4×4m when paired flat is present. Ground pivot, local +Z flow. Each occupied tier has input/output at (0,height,-2)/(0,height,2). Two end-to-end 2m pipe sections form each pipe route.

Full-height braces stay outside the route envelopes, along the side planes. Crossheads, short knees and curved pipe seats connect each occupied carrier to the posts. Empty slots have no carriers. Keep moving belt returns clear and reserve 0.6m above a single flat carrying plane or 0.8m above paired flat for the central goods envelope. This does not define the maximum size of arbitrary Large goods; routing must validate the actual cargo envelope later.

6.8m pipe support is an explicit extension for this rack. Existing standalone pipe supports keep their 5m maximum and 0.65m ground centreline. A future 0.15m transition is required between the old ground pipes and the rack ground slot. Previously approved standalone conveyors at absolute 2/4/6m remain available; their heights do not directly connect to this profile.

Produce scoped editable Blender files, three-LOD GLBs, front/reverse/end Godot renders, HTML and Markdown review. Author checks must cover support intersections, grounding, slot separation, port transforms in four rotations and independently controlled belt phases. Measure runtime triangles and surfaces. Per complete rack ceilings: 100k/65k/40k triangles near/medium/far and 64 surfaces; this is a prototype budget, not a production draw-call target. Preserve source, texture and artifact hashes and tool versions.

This pass is a straight-stack visual and contract study. It does not implement gameplay placement, crossing/branching routes, bends, elevation transitions, structural load ratings, simulation or walkways. No paid image generation, child agents or independent reviewer. Await owner visual approval before installation.
