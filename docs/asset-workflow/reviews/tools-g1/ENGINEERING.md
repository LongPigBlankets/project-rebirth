# Tools Room G1 · TL1–2

Owner-confirmed ladder: **G1 TL1–2, G2 TL3–4**. This pass builds G1 only. The old TL3 combined tools brief is design background; its powered extractor, oversized exterior storage and old fixed socket assignment do not apply.

The room stores, issues, sharpens and fits hand tools. An open timber counter carries a return tray and tally slate; drawers, pigeonholes and supported hanging tools make its purpose visible. A separate fitting bench has a vice, hand saw and carpenter’s square. The compact natural grindstone uses a foot treadle, crank and connecting rod. Its axle passes through two supported bearings, the outboard rod clears the frame, and its work rest and catch tray attach to the stand. Wheel and pedal are stopped: no powered drive, particles or working linkage animation is claimed.

The [Museum Wales treadle grindstone](https://museum.wales/collections/online/object/85793b04-ee98-385a-9105-ec447f4ce8b2/Treadle-grindstone/) and [Science Museum wooden foot lathe](https://collection.sciencemuseumgroup.org.uk/objects/co46333/wooden-turners-foot-lathe) support the historical mechanism choice. Dimensions, storage arrangement and the compact stand are authored adaptations, not replicas or manufacturing drawings.

The approved rustic attachment shell supplies its independent concrete foundation, stepped entrance, timber frame, roof and workshop doorway. Brick infill panels become timber boarding, with existing doorway trim retained. Shared timber, forged iron, working steel, slate and natural abrasive stone use existing texture sets. Manufacturing orange stays confined to the fascia. No new brick or concrete finish.

## Contract and review

4×4m footprint; 0.30m floor; 3.6m height limit; workshop/room-door-v1 mount; clear 1.06m central aisle. No service ports or external equipment. Socket checks cover all supported workshop hosts and four rotations. This visual attachment contract does not introduce new sockets on Workshop G1: room technology availability and chassis attachment availability remain separate integration work.

Every LOD has scoped bounds, aisle, UV and weathering checks, plus selected wheel/stand, linkage/frame, tools/storage and bench/shell intersection checks. Bolted joints, pegs and drawer supports intentionally touch; these checks do not prove every pair of objects is disjoint. Unmodified shell surfaces retain their geometry/material/UV/weathering hashes. Final renders are reviewed by the author; no independent reviewer or child agent.

Near, medium and far geometry are exported; Godot runtime captures include each LOD and the room mounted on G2–G4 workshop hosts. Runtime draw-call delta is measured in the Compatibility review scene; frame times include scene and vsync cost. Staged appearance review only: no gameplay integration, inventory behavior or operating animation yet.

## Front-facing hanging tools

A small timber tool board is bolted to the parked left front door on iron spacers. A hammer, file and open-jaw spanner hang by metal eyes on headed retaining pegs, facing the exterior entrance (+Z). The tools remain within the existing plot and outside the clear entry. The board belongs to RoomShell with the door; the current asset has no door-opening animation. Scoped checks include tool clearance from the board and door.
