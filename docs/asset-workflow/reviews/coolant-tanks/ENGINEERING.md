# Coolant Tank G1–G4

The owner approved condenser G3 v8, then requested a coolant-storage ladder: wooden tower G1, the existing metal tank as G2, and exotic-coolant G3/G4. The condenser acceptance is recorded separately. This pass creates appearance candidates and relabels the existing tank; it does not promote the new geometry or add thermal recipes.

## Preserved contract

G1–G3 occupy 3×3 tiles / 6×6 m. G4 is the owner-directed 4×4 tile / 8×8 m exception, containing a compact four-tower nitrogen bank and a separate horizontal helium Dewar forward of it. Every grade retains `coolant_out` at north offset [1,0], height 0.65 m. Preserve the northwest placement tile and grow east/south by 2 m each: the G4 centre moves +1 m on each horizontal axis, while its local physical pair moves to X −1±0.16, Z −4. These changes cancel, preserving both world-space socket positions, including after rotation. A future upgrade must reject occupied expansion tiles; no automatic enlargement is implemented here. Supply and return remain separate inside each new asset. The ladder reserves 6.8 m overhead; the existing G2 is shorter. Existing G2 placements do not acquire an automatic taller upgrade: a future upgrade system must check headroom and connected equipment.

G2 keeps its `coolant_valve` ID, GLB, Blender source, construction cost, research and port contract. Its displayed name and ladder metadata now identify it as G2. The relabel does not change save identity or pretend that its previously unresolved circulation has been implemented. Existing geometry has no new collision certification.

The legacy pair represents one logical liquid connection. Only liquid return is represented. Gas boil-off/recovery must not be sent through this liquid-only interface. The higher-grade recovery/fill service heads are local capped maintenance fittings, not newly functional network ports. Nitrogen is a gas-class catalogue good and helium is currently represented by Air Gas G4; neither is silently reclassified as a liquid. Phase-aware cryogenic goods, replenishment, pressure, energy, compatibility and recovery accounting need a separate gameplay pass.

## Grade mechanisms

**G1 / TL1 — Wooden tower.** A coopered wooden cistern, iron hoops, conical plank roof and braced timber legs. Floor bearers transfer the tank load to the posts and common-material masonry pads. The supply descends through a clear central bay, with a reachable manual valve; a separate return rises outside the frame. A ladder reaches a small timber landing. External pumping/head is required to refill the tank and return water; the tower does not circulate water indefinitely by gravity. This is a water-storage tower, not a packed evaporative cooling tower.

**G2 / TL3 — Metal tank.** The retained riveted/coated tank with sight tube and manual valve. This is the existing general coolant reservoir, suitable as the visual base for water/brine duties subject to a future compatibility specification. Its smaller structure reflects metal containment without a tall timber tower. No G2 geometry was regenerated for the regrade.

**G3 / TL4 — Nitrogen Dewar.** Vertical vacuum-jacketed storage with dished heads, skirt/anchors, insulated transfer lines, reachable controls and mechanical instruments. The small ambient pressure-building vaporiser warms a controlled nitrogen stream to support dispensing; it does not refrigerate the tank. The jacket's vacuum service tap is distinct from process outlets. Relief hardware is separate from ordinary coolant delivery. No permanent frost is painted onto sound insulation.

**G4 / TL5 — Four-container helium bank.** Four upright vacuum-jacketed nitrogen containers form a compact 2×2 bank at the former G2 tank position. With the northwest anchor retained, the old G2 centre maps to local X −1, Z −1 in G4. Tower centres are X −1.8/−0.2 and Z −1.8/−0.2: 1.6 m spacing leaves 0.32 m between the 1.28 m diameter shells. Shell tops are 5.05 m instead of 3.74 m (about 35% taller); relief outlets reach 5.63 m. A broad horizontal helium Dewar on concave saddles sits forward/south at X 0.6, Z 2.15. Its shell stays clear of the tower bank. Each container has an anchored skirt, reachable isolation valve, instrument and relief. Two outside supported headers and a low cross-header, clear of tower skirts and Dewar saddles, feed the separate nitrogen thermal shield; the helium circuit has its own sealed service head, recovery manifold and diagnostic panel. The larger site accommodates the five vessels, separated pipe routes and guarded service access. The nitrogen shield circuit never mixes with helium. A capped recovery connection represents an external recovery/liquefaction plant hookup; the asset has no invented onboard free reliquefier. Routine recovery and emergency relief are distinct. The sealed outer shell represents the nested internal insulation arrangement; detailed thermal internals are outside this visual model.

The selected coolant remains process-specific. An upgraded tank is not permission to feed helium or liquid nitrogen into a wooden tank, an ordinary water loop, or a condenser recipe that lacks appropriate temperature and pressure capability.

## Appearance and validation

G1 uses the shared timber texture with dark forged iron. G3/G4 use chemistry-green enamel, satin jackets, polished joints, dark alloy controls and the shared concrete foundation material. No new texture set is invented. All new grades use smooth swept tubes and dished vessels. Authoring remains editable; exported machinery is static.

New-grade pipe routes are checked against all authored meshes at every LOD with named intended joints; elbow centreline radius must exceed the tube radius. This checks surface intersections, not arbitrary volume containment or working animation. Blender and game captures are reviewed at common camera settings. Strict mesh/surface budgets and measured runtime limits remain enabled; colour/silhouette warnings are disclosed in REVIEW.md.

## Primary references

- [Rosenwach wooden water tanks](https://www.rosenwach.com/company-rosenwach-tank.php): cylindrical timber tanks, conical roofs and gravity-fed storage replenished by pumping.
- [Chart cryogenic bulk tanks](https://www.chartindustries.com/Products/Bulk-Cryogenic-Tanks): vacuum insulation, storage/delivery hardware and instrumentation.
- [Linde helium solutions](https://www.linde-engineering.com/products-and-services/plant-components/helium-solutions): separate nitrogen shielding of helium vessels.
- [Linde helium recovery](https://www.linde-kryotechnik.ch/products/helium-recovery-systems): recovery as a separate system of storage, treatment, compression and liquefaction equipment.

These are component-role references, not validation of miniature dimensions or operating capacity.
