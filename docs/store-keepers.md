# Storekeepers

Owner, 2026-12-25: "Make it so storage can have people assigned who are tasked with keeping it full or dispensing it out".

Storage, Mixed, Loose and Palletised Storage, Liquid Storage and Coolant Tanks each have two places for keepers (provisional). They work without any. The two arrow keys on the workers plate choose the duty: in, or out.

| Store | Keep it full | Give out |
|---|---|---|
| Liquid Storage, Coolant Tank | Fetches water from the nearest river bank | Carries water to Coolant Tanks (from Liquid Storage only), gardens, and up to 100 L of drinking water to Storage |
| Loose Store | Brings in its good from the ground | Loads its good into vehicles parked within 30 m, and carries it to repair sites within 500 m |
| Palletised Storage | Brings in the packed goods lying about | The same, with the good the player picks. With none picked, tops up what a vehicle already carries |
| Storage, Mixed Storage | Brings in anything lying about, then keeps 100 L of drinking water | The same |

- A keeper carries 6 kg a trip, as much as a Wheelbarrow; other settlers carry 2 kg. Goods a person cannot lift by hand, such as Slag and Steel, still need a vehicle.
- The most important place goes first (priority 1 to 10), then the nearest.
- Keepers eat, drink and sleep like everyone else and then return to the store.
- Sending someone with goods in hand to a store by secondary click still only delivers them. Assigning them on the workers plate makes them a keeper.
- Stock belongs to the whole settlement, so buildings use it without anyone carrying it. Giving out matters for vehicles, repair sites and water.

`scripts/store_keepers.gd` works out each keeper's next step from what they hold and where they stand. Slots: `Definitions.KEPT_STORES`. Command: `store_duty` with `building`, `duty` (`fill` or `give`) and `good`. Test: `tests/store_keepers_test.gd`.
