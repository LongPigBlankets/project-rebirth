# A petrochemical plant for grades 1 and 2

*Plan of 25 December 2026, waiting for the owner. Only the stale diesel order is in the game (owner's yes, 26 December). All rates, crews, heights and power figures marked as proposals are provisional.*

**27 December: smaller, denser versions of this plan are proposed in [module-footprints.md](module-footprints.md).**

![Three footprints at one scale](plans/petrochem-options.png)

![The recommended layout](plans/petrochem-recommended.png)

![How tall each module is](plans/petrochem-heights.png)

**Recommendation: option B, 120 × 64 m along a road.** It holds every module, grows eastward in three stages, and keeps fuel stores 20 m from fire and 55 m from the flare. Option A (80 × 80 m) loses coal gas and sulfur, and boxes in stage 1. Option C (120 × 108 m) needs 69% more land.

Rates below use the proposed orders in the recipe review below.

## Modules

Yes, they scale up like the steelworks: all eight process modules and the flare are between 12 × 12 and 24 × 20 m.

| Module | From → plot | Tallest | Main machine | Crew | An hour |
|---|---|---|---|---|---|
| **Diesel Works** | new; `settling_tank_g1`, `liquid_filter_g1` → 24 × 20 m | 18 m | Cone tank and three clay towers | 2 | 20 stale → 16 diesel, or 9 medium → 8 |
| **Crude Column** | `process_column` 12 × 12 → 20 × 20 m | 32 m G1, 40 m G2 | One fat tower | 2 | 30 crude → 9 light, 9 medium, 10 heavy, 2 fuel gas |
| **Light Oil Column** | second `process_column` → 16 × 12 m | 28 m | Two slim towers | 1 | 10 light → naphtha, then solvent |
| **Cracker** | `gas_reactor` 6 × 6, `coking_furnace` 8 × 6 → 24 × 20 m | 38 m | Two drums under drilling derricks | 3 | 10 heavy → 2 methane, 2 fuel gas, tar; or coke |
| **Vacuum Column** | `process_column_g2` → 16 × 14 m | 30 m | Squat, wide tower | 1 | 10 heavy → 3 lubricant, 6 residue; or road tar |
| **Gas Reformer** | `flow_heater_g1`, 20 × 26 m since 27 December | 20 m | Firebox full of hanging tubes | 2 | 3 fuel gas G1 → 6 G2 |
| **Gas Washer** | `contactor` 6 × 6 → 14 × 14 m | 24 m | Two spray towers | 1 | 2 coal gas G1 → G2; or sulfur from sour water |
| **Coal Gas Bench** (optional) | `retort` 8 × 6 → 20 × 14 m | 14 m | Brick wall of retorts | 4 | 11 coal → 2 coal gas, 6 fuel coal |
| **Flare** | new → 12 × 12 m | 40 m | Guyed stack | 0 | Burns gas nobody takes, so nothing stops |

Reused: three Heat Sources (20 × 14 m, one worker each; drawn at grade 1 height, grade 2 is 13 m), Large Exhaust Chimney (40 m), Exhaust Chimney (22 m), Coolant Tank. Grade 2 keeps the plot and doubles the pace (my assumption).

No Compressor is needed: a grade 1 Gas Pipe carries 6 an hour, and the plant makes 6 in two pipes.

## Stale diesel

**In the game since 26 December:** a Settling Tank (TL2) turns 20 stale diesel and 2 clay filters into 16 diesel and 4 oil waste in an hour, without heat. It is the stand-in until the Diesel Works is built.

The **Diesel Works** freshens it. Water settles out in the cone and clay takes out the gums. The ruins hold 14,200 L, about 710 hours of work for 11,360 L of diesel. A grade 2 Heat Source could then burn its oil waste.

## Fuel for boilers

One unit of fuel is taken as one hour of heat, as in the Heat Source today.

| Way to run it | Fuel an hour | Own use | Left for boilers |
|---|---|---|---|
| Burn heavy oil as it is | 10 heavy oil, 2 fuel gas | 2 | **10** |
| Crack it to gas | 4 fuel gas, 2 methane | 3 | **3** |
| Coal Gas Bench as well | 2 coal gas | 0 | **2 more** |

Burn heavy oil in boilers beside the plant, and crack only what must travel by gas pipe. Fuel gas G2 is for chemicals, not boilers.

## Stores and supplies

- **On the lorry lane:** stale diesel, diesel, kerosene, light oil, two crude, heavy oil, lubricant, coal, and Mixed Storage for clay, tar, sulfur and solvent drums.
- **Inside:** solid fuel, oil waste, water, coke and two `gas_storage_g2` (12 × 12 m). The grade 1 holder takes no methane.
- **Supplies (guesses):** about 8, 24 and 48 kW by stage; about 10 water an hour, more than a hand pump gives.
- **Steam and heat** pass only by touch, so hot modules stand together.

## Building order

1. **Diesel Works** (TL2, crew 3): Heat Source, Exhaust Chimney and five stores. No oil well needed.
2. **Crude** (TL3, crew 7): Crude Column, Light Oil Column, second Heat Source, large chimney. Adds kerosene, naphtha and solvent.
3. **Gas and heavy oil** (TL3, crew 19): Cracker, Vacuum Column, Reformer, Washer, Flare, third Heat Source, holders. Adds methane, lubricant, road tar and sulfur.

## The giant refineries

`petroleum_refinery_g1` and `petrochemical_plant_g1` (40 × 120 m, TL4) should follow this plant, not compete with it. **They clash today:** each runs one order at a time, at most 20 crude an hour in 4,800 m², against 30 here with every step running together. Give the giants at least 90 crude an hour.

## Limits of this plan

Pipes step over each other in 11 places in option B; I did not find a rule that allows it. Heat Source 3 and the large chimney are reached only from the open north side.

## Questions for you

1. Freshening diesel at TL2, before any oil well: **yes** (owner, 26 December).
2. May boilers burn heavy oil directly?
3. Should wells give 10 L an hour, or should crude mainly come by lorry?
4. Do you want coal gas here, or beside the steelworks' coal?

---

## Recipe review: crude oil, stale diesel and boiler fuel

Checked against `production.json` and `recipes.json`. One batch takes one game hour. "Half speed": the game lets a building one grade lower make goods of grade 2 and up.

**Finding:** most goods can be made, but diesel from crude only from Tech Level (TL) 4, methane never from crude, and no boiler burns the plant's fuels.

### The chain today

| Step | Order | In → out | Earliest host |
|---|---|---|---|
| Split crude, five cuts | `order_light_oil_1_84032542c276` and four more | 10 crude → 2 light + 2 medium + 6 heavy (this cut) | `process_column_g1`, TL2 |
| Kerosene | `order_kerosene_1_75bb21ee5323` | 1 medium → 1 | same, TL2 |
| Naphtha G2 | `order_naphtha_2_1d252230ba1d` | 1 light → 1 | same, half speed |
| Solvent G2 | `order_solvent_2_5b42ede540b1` | 1 naphtha → 1 | same, half speed |
| Fuel gas G1 | `order_fuel_gas_1_0e0e7d85650f` | 1 heavy + 1 heat → 1 gas + 1 olefins + 1 light | `gas_reactor_g2`, TL4 |
| Fuel gas G2 | `order_fuel_gas_2_a6af2b673920` | 1 fuel gas G1 + 1 steam → 1 | `flow_heater_g1` (Reformer G1), TL3 |
| Diesel G2 | `order_diesel_2_890c4fe6ca89` | 1 medium + 1 hydrogen → 1 + 1 sour water | `petroleum_refinery_g1`, TL4 |
| Fresh from stale | `order_diesel_2_80027911464e` | 20 stale + 2 filter media G1 → 16 + 4 oil waste | `settling_tank_g1`, TL2 |
| Sulfur | `order_water_1_5ef912b72df5` | 1 sour water + steam, power, filter G2 → 1 each of water, sulfur, ammonia, sludge | `contactor_g2`, TL3 |

Plastics feedstock: olefins and aromatics exist at G1. Early supplies are reachable: filter media G1 from clay and G2 from charcoal and steam at a Workshop, hydrogen from `electrolyser_g1` (TL2).

### What is missing or broken

1. **Fixed 26 December: stale diesel waited for TL4** and needed one filter per litre.
2. **Crude never gives methane.** Only `oil_g2` on a gas field does (TL4). No crude cut gives any gas.
3. **Boiler fuels cannot be burned.** `boiler` and `heat_source` take solids only. Nothing burns coal gas or oil waste. Heavy oil needs oxygen and `burner_g3` (TL4). Methane, fuel gas and diesel burn in `burner_g2`.
4. **Wells cannot feed a plant.** One litre costs 1 MWh: 125 hours of an 8 kW generator. All six surveyed oil fields hold 5,600 L, less than the stale diesel.
5. **Dead ends.** Kerosene has no recipe, only aircraft flights. Vacuum residue goes only to the coker. Petroleum makes no road tar. Oil waste is discharged until `waste_g2` (TL5).
6. **Weight from nothing.** The fuel gas order turns 0.95 kg into 2.7 kg; `order_vacuum_residue_1_30c375e46c25` and the sulfur order also gain.
7. **Splitting crude is free.** No heat, and crude grade changes nothing.
8. **Two names for one gas.** The same retort, coal and heat make Coal Gas or Retort Gas. The condenser then turns Retort Gas into Fuel Gas G1, which is LPG.
9. **Odd hosts.** `contactor_g1` (a scrubber) makes gas from coal; `separator_g1` (a hand jig) purifies fuel gas.

### Proposed fixes (my numbers, all provisional)

| | Module | Order |
|---|---|---|
| P1 (done, at the Settling Tank) | Diesel Works, TL2 | 20 stale diesel + 2 filter media G1 → 16 diesel G2 + 4 oil waste |
| P2 | Diesel Works | 10 medium + 1 filter media G1 → 9 diesel G2 + 1 oil waste |
| P3 | Crude Column | 30 crude + 1 heat → 9 light + 9 medium + 10 heavy + 2 fuel gas G1 |
| P4 | Cracker | 10 heavy + 1 medium heat → 2 methane + 2 fuel gas G1 + 1 olefins + 1 light + 3 tar G1 |
| P5 | Vacuum Column | 10 heavy + 1 heat → 3 lubricant + 6 vacuum residue |
| P6 | Vacuum Column | 10 vacuum residue + 1 heat → 9 tar G2 (road tar) |
| P7 | Gas Reformer | 1 fuel gas G1 or methane + 1 steam → 2 fuel gas G2 |
| P8 | Coal Gas Bench | 11 coal G2 → 2 coal gas + 6 fuel coal G2 (for coke) + 0.5 tar + 1 ammonia liquor |
| P9 | Gas Washer | 10 sour water + 1 steam → 8 water + 1 sulfur + 0.5 ammonia + 0.5 toxic sludge |
| P10 | Heat Source G2, one medium heat from | 1 methane, fuel gas G1, coal gas G1–G2, diesel G2, kerosene or heavy oil; or 2 fuel gas G2 or oil waste |
| P11 | Wellhead | 10 crude for 0.008 MWh; fields unchanged in batches, so ten times the oil |

P1 to P9 gain no weight. Do P1 and P10 first. P7 needs P10's two-for-one rate and a G1-only cap on `order_heat_2_da4db37325ba`, or reforming would double the heat for free. For item 8, drop Retort Gas.

Real-world support: [oil gas](https://chestofbooks.com/architecture/House-Construction/Chapter-II-Oil-Gas.html) gave about 80 cubic feet a gallon, and tar for a third of the oil (P4). [Clay cartridges](https://www.energy-xprt.com/downloads/facet-clay-treater-cartridges-datasheet-1038848) take gums out of fuel (P1); I found no source for decades-old diesel.
