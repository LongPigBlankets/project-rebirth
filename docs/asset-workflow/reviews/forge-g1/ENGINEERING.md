# Forge Room G1 — TL2

This is the first staged attachment of the revised room plan. Mechanical and Electrical remain separate G1/TL2–3 → G2/TL4–5 chains. Computer/TL3 → HPC/TL5 is one two-grade chain. Forge alone has three grades: TL2, TL3–4, TL5. See `data/catalog/workshop_room_ladders.json`.

The 4×4m room is independently founded and supported. Its floor and Mount are 0.30m above grade; the host doorway remains 1.6×2.15m. No G1 workshop socket is claimed. All G2, G3 and G4 bays accept the same room; a host-owned collar bridges the differing wall setbacks. Placement and research gameplay are not implemented in this asset review.

A manually cranked centrifugal blower feeds a bottom-blast firepot under the coke bed. A hollow sheet-metal gathering hood discharges into an open brick flue; an iron lintel supports the small inlet. The exposed stack stays in a narrow named ForgeStack envelope, reaching 8.4m above grade to remain above the approved 7.4m host roofs on upgrade. This visual clearance is not a certified chimney/draught calculation. Only this named component and exact part ID may exceed the normal room height.

The anvil bears on a timber stump. The vice bench has four legs and a supported tool rack. The quench trough has separate walls and an inset water surface. Fuel, ash and equipment remain inside the reserved room plot, with a clear central access route. The roof is cut around the stack; the outward posts bear on the side masonry. All masonry uses the existing Shared_Brick token and its original colour, normal and roughness maps, at the process-chamber wall/dome density of 0.24 repeats per metre. The texture carries the brick bond; there is no separate forge brick pattern or rebake. Dark forged iron, working steel, timber, reclaimed sheet, fired brick and the shared concrete finish reflect TL2 construction; the small blue fascia denotes metallurgy.

## Checks and limits

Blender checks all LOD envelopes, access, roof/stack intersections, open chimney bore and post bearing. Godot checks exported markers and all 16 host bays at four chassis rotations, the exact floor mount, occupied socket rejection and the part-specific height exception. These checks do not prove every possible interpenetration or engineering load; multi-view visual review remains required.

The static crank is a separate export group; there is no running crank/coal/smoke animation yet. No new goods ports, heat production recipes or consumption behavior are implied. The candidate uses a declared 16-surface allowance and measured draw calls; it is not promoted against the older production surface cap.

Manual blower mechanism reference: [Centaur Forge Active 35 hand-crank blower](https://www.centaurforge.com/Active-35-Hand-Crank-Blower/productinfo/PRI35/). The asset is an original game-scale model, not a product replica.
