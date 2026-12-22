# Combat, defence and sanitation — first playable pass

## Equipment and production

Select a settler, choose a weapon or armour in their Combat section, then use
**Collect equipment at Armoury**. They physically visit a usable Armoury before
taking that item from communal storage. Replacing equipment returns the old item;
Unequip returns both weapon and armour. Armoury needs no workers. Equipped items
are counted in the resources inventory, separately from available stock.

| Recipe | Facility | Inputs | Output |
| --- | --- | --- | --- |
| Convert tools | Rudimentary Workshop or Workshop | 1 Tools, any grade | 1 Blunt Weapons G1 |
| Improvised blunt weapon | Rudimentary Workshop or Workshop | 2 Scrap + 1 Wood | 1 Blunt Weapons G1 |
| Steel blunt weapon | Workshop | 2 Steel Parts | 1 Blunt Weapons G2 |
| Tan leather | Rudimentary Workshop or Workshop | 2 Hides | 1 Leather |
| Scrap armour | Rudimentary Workshop or Workshop | 3 Scrap + 2 Leather | 1 Armour G1 |
| Composite armour | Workshop | 2 Steel + 1 Plastic + 1 Fabric | 1 Armour G2 |

New recipes use the existing 8-hour base cycle and staffing/skill modifiers. The
upgraded recipes require the existing Workshop unlock. Hunting produces one hide
per Wild Game gathered. Ranged Weapons, Plastic and Fabric have **no manufacturing
recipes**: they come from two new exploration caches. Exploration within 10m or
a staffed Watchtower within 200m reveals them. Existing saves receive these caches
once on loading, without resetting the settlement.

Recipe quantities not specified in the request are initial balancing defaults.
Blunt G2 currently has the same damage as G1; its additional damage bonus was not
specified. The older salvage Weapons good remains usable with blunt statistics.
All goods, grades and recipes are authored in JSON and feed the goods table/graph.

## Fighting

Settlers and attackers have **100 combat HP**, independent of their needs/health.
Select a settler and secondary-click a spotted attacker to pursue it. Settlers
also defend themselves when an enemy enters weapon reach. An explicit move order
allows retreat; reassigning cancels pursuit. Interrupted journeys resume when
combat ends. Dead units disappear from the map and roster.

| Weapon | Damage | Attacks / game-minute | Reach from body edge |
| --- | ---: | ---: | ---: |
| Unarmed | 1 | 1 | 0m |
| Blunt G1/G2 | 3 | 1 | 0.5m |
| Ranged G1–G5 | 6 | 2 | 20m |

All valid attacks hit. Weaponry doubles damage; Armour G1 reduces incoming damage
by 15%, G2 by 30%: `damage × skill multiplier × (1 − armour reduction)`.
There is no ammunition consumption or extra random modifier in this first pass.

**Darkness.** Ranged Weapons G1–G4 (air-pump weapons, black-powder firearms, simple bolt rifles, advanced
modern rifles) lose **75 %** of their damage against a target in the dark: between 19:00 and 05:00 with
no lit building within 10 m of the target. A finished campfire, kiln, furnace or kitchen of any grade counts as
lighting. **Ranged G5 (night-capable weapons) takes no malus.** Melee weapons are unaffected, and
the rule applies to raiders' ranged weapons as well. The numbers live in
`data/catalog/combat.json` under `darkness`; `tests/combat_darkness_test.gd` covers them. All
five grades share the base ranged statistics above for now; only the darkness rule tells them apart.
A new game starts at 00:00, so a fight in the first five game-hours is a night fight unless it happens by a fire.
Building footprints block attack lines; terrain-height line-of-sight is not yet
modelled. Enemies use the existing terrain navigation and collision avoidance,
and attack buildings if settlers are sheltered or unreachable.

Enemy sighting switches fast-forward to **1×**, the slowest level (a paused game stays
paused). At 1× an in-game hour takes six real seconds. Day/night lighting works at this
speed. Combat is resolved in fixed two-game-second steps while enemies exist;
the cheaper normal simulation cadence remains in use otherwise.

## Buildings

The new **Defence** menu contains Spike Pit G1, Minefield G2, Fortification, Watchtower and
Armoury. Medical Station and Latrine are under **Amenities**. Buildings now use the
[construction costs and starting supplies](construction-and-starting-supplies.md)
system; their material costs are displayed in the build menu.

- **Spike Pit G1** occupies a 3 × 3 m square within four tiles. Old saves retain a single tile.
- **Minefield G2** occupies 10 × 10 m. Five lights show when the field is active.
- Settlers can cross either grade. Each applies 10 damage once per site and requires no staff. Use the inspector to reset the site.
- **Fortification** blocks passage and requires no workers.
  Destroyed barriers disappear and stop blocking navigation.
- **Watchtower:** up to two assigned workers, one physically present is sufficient.
  Reveals all hidden caches and attackers within 200m. Within 50m of a usable tent,
  attracts groups cycling through 3, 4 and 5 refugees every 72 staffed hours.
  Sleeping/unmanned time does not count; extra towers do not multiply arrivals.
  Refugees walk to camp and become ordinary settlers. The pre-existing day-12
  refugee event remains separate. The cadence and base radius are tuning defaults.
- **Armoury:** equipment collection, no workers.
- **Improvised Medical Station:** two worker slots, one patient at a time, up to 5 a day.
  The G2 clinic treats 25 a day in 5 beds and the G3 centre 150 in 30. Each settler
  treated uses 1 Medicine, which lasts them until midnight.
  Injured settlers visit automatically when a doctor is present. A healthy worker
  heals 10 HP/hour, a Medical-skilled worker 30. The strongest worker leads and a
  second contributes 25%, matching the existing assistant rule; condition and
  worker wellbeing also affect throughput. Jonah (fourth founder) has Medical,
  including migration of pre-combat saves. Working doctors earn Medical practice
  only while the patient is present. No staff means no healing.
- **Latrine:** no assigned workers; one visitor at a time for 30 game-minutes.
  Each completed daily visit produces **1 Biowaste**, stored locally up to 1000.
  Full latrines reject further visits. Waiting settlers continue their jobs rather
  than crowding the entrance. Visits interrupt/resume work and persist across
  saves. Biowaste cannot currently be removed or hauled; no disease penalty for
  missing a visit has been invented.

## Persistence and checks

Combat HP, equipment, enemies, cooldowns, interrupted routes, visits, local waste,
trap state, building damage, discovery and refugee timing are saved. Null/missing
combat data defaults to healthy, unarmed settlers. New state lives in dedicated
combat/support scripts behind the existing simulation snapshot/command boundary;
UI and procedural visuals do not own combat outcomes.

Dedicated tests: `combat_support_test.gd`, `combat_integration_test.gd`, and
`combat_render_test.gd`. They cover production, damage/rates, deaths, retreat,
equipment conservation, save/load interruptions, medical care, exclusive latrines,
watchtower discovery/refugees, barriers, cheats, menu membership and rendered UI.
See [cheats](cheats.md) for `spawn enemies 10`.
