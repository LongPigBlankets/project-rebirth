# Approved flat conveyor installation

Eight G1–G4 single/paired assets from build-v5 installed under assets/conveyors/flat and listed in the Transport menu. Placeable prototypes retain the accepted geometry and logical seam anchors. Ordinary tile-centred ports would offset the paired centreline, so the precise anchors are retained in transport_contract until linear route integration.

136 headless installation checks passed: catalog/technology/menu, model factory, LOD binding, travel shader, anchors in all rotations, map placement and save/load. 911 catalog consistency checks passed. Costs/research are generated provisional values. Goods transport, capacities, route construction and power demand remain deferred.

Accepted source and installed GLB hashes are recorded in installed.json; shared textures are deduplicated on installation. The flat builder was subsequently made import-safe so trough belts reuse its material/frame/drive functions. Installed approved geometry was not rebuilt or changed. Runtime bind() now works for both candidates and installed scene resources without disabling game LODs.
