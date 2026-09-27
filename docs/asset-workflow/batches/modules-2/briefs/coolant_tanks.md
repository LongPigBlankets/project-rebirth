# Component briefs: coolant_tanks

Rendered from `coolant_tanks.json` by `tools/component_briefs.py render`. Edit the JSON, not this file.

## Coolant Tank G1 · Wooden tower (`coolant_tank_g1`)

coolant_tank · G1 · TL1 · chemistry · module · footprint 3×3, up to 6.8 m

**Role.** Coolant storage and delivery; does not manufacture refrigeration.

**Real machine.** Coopered wooden water cistern on a tapered, cross-braced timber tower; conical plank lid, iron hoops and reachable manual valve.

**Why it is better than the rung below.** Improved containment, insulation and control of the selected coolant; not a universal drop-in fluid substitution.

**Hero.** Coopered wooden water cistern on a tapered, cross-braced timber tower; conical plank lid, iron hoops and reachable manual valve.

**Tall element.** Reserve 6.8 m headroom for every grade; the current G2 remains shorter.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `coolant_out` | [1, 0] | north | out | liquid | 0.65 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Storage vessel and foundation | Contain the selected coolant and support its weight | Coopered wooden water cistern on a tapered, cross-braced timber tower; conical plank lid, iron hoops and reachable manual valve. | wood, iron, concrete | inside 6×6 m site |
| Supply and liquid-return manifold | Keep supply separate from return and provide isolation | North dock X ±0.16, Y 0.65, Z −3; individual internal pipes, reachable isolation controls | iron | existing G2 north interface |

**Paths.**
- coolant_out supply leg -> compatible load; separate liquid-return leg -> tank. The paired dock is one legacy logical connection, not a gas recovery connection.
- Externally replenished water -> wooden cistern -> manual supply valve. An external pump/head must lift returning water; no self-sustaining gravity circulation.

**Paint.** painted: Natural unpainted timber and iron; plain: Shared concrete; forged iron for structure; higher grades use satin jackets and polished fittings.

**Accents.** none

**Moves.** nothing

**States.** idle: Static rest geometry; running: Fluid levels, thermal balance and recovery states are future work

**Differs from the rung below.** Coopered wooden water cistern on a tapered, cross-braced timber tower; conical plank lid, iron hoops and reachable manual valve.

**Capital components.** vessel, piping

**Open questions.**
- Existing nitrogen and air_gas catalogue goods are gas-class; liquid nitrogen/helium need explicit future phase-aware goods and recipes.
- The legacy paired connector only models liquid service. Boil-off recovery must not silently use a liquid-only network port.
- Higher grades need compatible connected equipment and coolant handling; unchanged geometry alone is not a functional upgrade guarantee.

## Coolant Tank G3 · Nitrogen Dewar (`coolant_tank_g3`)

coolant_tank · G3 · TL4 · chemistry · module · footprint 3×3, up to 6.8 m

**Role.** Coolant storage and delivery; does not manufacture refrigeration.

**Real machine.** Vertical vacuum-jacketed liquid-nitrogen tank with smooth dished heads, pressure-building coil, guarded valves and cryogenic transfer lines.

**Why it is better than the rung below.** Improved containment, insulation and control of the selected coolant; not a universal drop-in fluid substitution.

**Hero.** Vertical vacuum-jacketed liquid-nitrogen tank with smooth dished heads, pressure-building coil, guarded valves and cryogenic transfer lines.

**Tall element.** Reserve 6.8 m headroom for every grade; the current G2 remains shorter.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `coolant_out` | [1, 0] | north | out | liquid | 0.65 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Storage vessel and foundation | Contain the selected coolant and support its weight | Vertical vacuum-jacketed liquid-nitrogen tank with smooth dished heads, pressure-building coil, guarded valves and cryogenic transfer lines. | iron, blue, concrete | inside 6×6 m site |
| Supply and liquid-return manifold | Keep supply separate from return and provide isolation | North dock X ±0.16, Y 0.65, Z −3; individual internal pipes, reachable isolation controls | iron | existing G2 north interface |
| Pressure and vacuum service | Manage storage pressure and insulation servicing without pretending to refrigerate the contents | Reachable valve bank, capped warm-jacket vacuum tap, pressure instruments and distinct relief line; high lines have physical support brackets | iron, safety_yellow, cabinet_grey | outside insulated shell; controls at ground-service height |

**Paths.**
- coolant_out supply leg -> compatible load; separate liquid-return leg -> tank. The paired dock is one legacy logical connection, not a gas recovery connection.
- Tank liquid -> regulated ambient pressure-building vaporiser -> tank headspace; small pressure-management loop stays separate from the main coolant delivery.
- Tank relief -> dedicated open safety discharge.

**Paint.** painted: Restrained chemistry-green enamel on jacket bands; plain: Shared concrete; forged iron for structure; higher grades use satin jackets and polished fittings.

**Accents.** safety_yellow: service guards clear of dock; cabinet_grey: instrument panels

**Moves.** nothing

**States.** idle: Static rest geometry; running: Fluid levels, thermal balance and recovery states are future work

**Differs from the rung below.** Tall vacuum-jacketed vessel with dished heads replaces the short coated metal reservoir.; Separate ambient pressure-building loop, relief and protected instruments support cryogenic dispensing.

**Capital components.** vessel, piping

**Open questions.**
- Existing nitrogen and air_gas catalogue goods are gas-class; liquid nitrogen/helium need explicit future phase-aware goods and recipes.
- The legacy paired connector only models liquid service. Boil-off recovery must not silently use a liquid-only network port.
- Higher grades need compatible connected equipment and coolant handling; unchanged geometry alone is not a functional upgrade guarantee.

## Coolant Tank G4 · Four-container helium bank (`coolant_tank_g4`)

coolant_tank · G4 · TL5 · chemistry · module · footprint 4×4, up to 6.8 m

**Role.** Coolant storage and delivery; does not manufacture refrigeration.

**Real machine.** Four tall upright nitrogen containers in a compact 2×2 bank at the old G2 reservoir position, with the horizontal helium Dewar forward in the enlarged 8×8 m site.

**Why it is better than the rung below.** Improved containment, insulation and control of the selected coolant; not a universal drop-in fluid substitution.

**Hero.** Four tall upright nitrogen containers in a compact 2×2 bank at the old G2 reservoir position, with the horizontal helium Dewar forward in the enlarged 8×8 m site.

**Tall element.** Reserve 6.8 m headroom for every grade; the current G2 remains shorter.

| Port | Tile | Edge | Kind | Class | Height | Carries |
|---|---|---|---|---|---|---|
| `coolant_out` | [1, 0] | north | out | liquid | 0.65 m | [] |

| Component | Function | Form | Materials | Place |
|---|---|---|---|---|
| Storage vessel and foundation | Contain the selected coolant and support its weight | Four tall upright nitrogen containers in a compact 2×2 bank at the old G2 reservoir position, with the horizontal helium Dewar forward in the enlarged 8×8 m site. | iron, blue, concrete | Four-tower bank centred at local X −1, Z −1 (original G2 world position); Dewar centre X 0.6, Z 2.15 in forward/south expansion. |
| Supply and liquid-return manifold | Keep supply separate from return and provide isolation | Preserved north edge tile [1,0], dock height 0.65 m; local paired socket centres X −1±0.16, Z −4; fixed northwest placement anchor preserves world positions. | iron | existing G2 north interface |
| Pressure and vacuum service | Manage storage pressure and insulation servicing without pretending to refrigerate the contents | Reachable valve bank, capped warm-jacket vacuum tap, pressure instruments and distinct relief line; high lines have physical support brackets | iron, safety_yellow, cabinet_grey, led_teal | outside insulated shell; controls at ground-service height |
| Four coolant containers | Independently isolated nitrogen supply for the separate helium thermal shield; fluids never mix | Four upright dished containers on anchored skirts; outer isolation valves, short reliefs, two supported outside headers and a low cross-header clear of skirts and saddles. | iron, blue | 2×2 bank at X −1.8/−0.2, Z −1.8/−0.2; 1.6 m centre spacing, 0.32 m shell clearance; towers 5.05 m to shell top (about 35% taller), 5.63 m including relief. |

**Paths.**
- coolant_out supply leg -> compatible load; separate liquid-return leg -> tank. The paired dock is one legacy logical connection, not a gas recovery connection.
- Four nitrogen containers -> two isolated collection headers -> separate internal nitrogen thermal shield -> dedicated nitrogen discharge. Never mixes with helium.
- Helium service head -> capped recovery manifold for an external recovery plant; independent emergency relief. Future recovery and replenishment routes are not game ports yet.

**Paint.** painted: Restrained chemistry-green enamel on jacket bands; plain: Shared concrete; forged iron for structure; higher grades use satin jackets and polished fittings.

**Accents.** safety_yellow: service guards clear of dock; cabinet_grey: instrument panels; led_teal: diagnostics

**Moves.** nothing

**States.** idle: Static rest geometry; running: Fluid levels, thermal balance and recovery states are future work

**Differs from the rung below.** Compact four-tower coolant bank behind a forward horizontal helium Dewar replaces the single vertical nitrogen vessel.; Independent shield supply, recovery head and digital diagnostics.; Owner-authorized 8×8 m site; reserve east/south expansion while preserving north connection tile and height.

**Capital components.** vessel, piping

**Open questions.**
- Existing nitrogen and air_gas catalogue goods are gas-class; liquid nitrogen/helium need explicit future phase-aware goods and recipes.
- The legacy paired connector only models liquid service. Boil-off recovery must not silently use a liquid-only network port.
- Higher grades need compatible connected equipment and coolant handling; unchanged geometry alone is not a functional upgrade guarantee.
