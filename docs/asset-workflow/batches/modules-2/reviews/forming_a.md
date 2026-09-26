# Review: `forming_a` — press_g1-g4, machine_tool_g1-g4, joining_g1-g4

**Verdict: revise.** 4 critical, 8 major, 6 minor. The engineering voice is strong and the real-world
references are real, but eight of the twelve modules carry a port layout that cannot be connected, and two of
the four hero mechanisms do not work at the numbers the brief gives them.

## Findings

### Critical

| id | lens | evidence | required correction |
|---|---|---|---|
| **press_g1-g4, joining_g1-g4** (8 modules) | 3 contract | `heat_in` west `[0,0]` and `stock_in`/`parts_in` west `[0,1]` are both on the west edge. Heat connects only "between two touching modules" (`docs/design/buildings-and-modules.md:197`; `modules-1/BRIEF.md:32`: "Connections only form between facing ports on touching edge tiles"). Burner G1-G4 is `[3,3]` with `heat_out` at `[2,1]` — its **middle** row — so a docked Burner always occupies the west column at pad rows −1, 0 **and +1**. Row +1 is the tile the stock conveyor must stand on. Every `circuits` block in all eight briefs names both pairings as if they coexist. The same class of clash is already logged for a sibling module in `modules-1/COORDINATION.md:43`. | Take `heat_in` off the west edge. **Press:** `heat_in` → north `[0,0]` (Burner rotated, `heat_out` facing south, covering pad columns −1/0/1) and move `mechanical_in` from north `[2,0]` to north `[4,0]` so the Shaft: Tee (columns 3-5) clears the Burner; the forge/furnace stays north-west with the throat entering its north wall, and the west column is left free so the claimed Rolling Mill dock actually works. **Joining:** `heat_in` → north `[0,0]` and `mechanical_in` → south `[1,2]` (see next row). Do not solve it by moving `stock_in`: the briefs' claim that a Rolling Mill `product_out` (east `[5,1]`, its middle row) docks straight on requires `stock_in` to stay at west row 1. |
| **joining_g1, joining_g2** | 3 contract | North edge is 4 tiles and carries `mechanical_in [1,0]`, `filler_in [2,0]`, `exhaust_out [3,0]`. Mechanical is a half coupling to a Shaft: Tee, `[3,3]` with `shaft_south` at `[1,2]` — its middle column — so the Tee covers pad columns 0, 1, 2. Column 2 is the tile the `filler_in` conveyor must start on. (Exhaust and palletized may be tile runs; mechanical is not, so the clash stands under either reading.) | Move `mechanical_in` to **south `[1,2]`**, 1.05 m — the south edge is empty on all four Joining rungs and the Tee then covers south columns 0-2. `filler_in` stays north `[2,0]`, `exhaust_out` stays north `[3,0]`. Carry the same offset into `joining_g3`/`g4`'s `contract_delta` text, which currently names the dropped port as north `[1,0]`. |
| **press_g2** | 1 numbers | The board is bolted into the tup and rises with it. `form`: board 4.2 m, friction rolls at 4.6 m, tup travelling 0.9-3.4 m (a 2.5 m stroke), tup 0.9 m deep. Tup up ⇒ board bottom ≈ 4.3 m ⇒ **board top ≈ 8.5 m**, against `height_max` 6.0 and a `tall_element` declared at 5.80 m. The geometry is also self-contradictory: a board short enough to top out at 5.80 m (≈1.5 m) could never reach rolls at 4.6 m with the tup down. A 500 kg Chambersburg-class board hammer has a 0.8-1.4 m stroke, not 2.5 m. | Cut the stroke to about **1.2 m**, drop the friction rolls to about **3.6 m**, shorten the board to about **2.6 m**, and restate the tall element as the board top at 5.6-5.8 m when the tup is up. Standards can stay 5.2 m. Update `moving_groups.Tup` ("rises 2.5 m") to match. |
| **press_g1** | 1 mechanism | Drive chain as written: 120 rpm line shaft (batch standard, `modules-1/BRIEF.md:34`) → 0.90 m fast pulley → 0.20 m belt → **0.75 m** cam pulley. That is a step-**up** to ≈144 rpm; with four wipers on the cam wheel that is ≈**576 blows/min**, not the ≈70 stated in `efficiency_story` and `moving_groups.CamWheel`. Factor of ~8 out. `modules-1/COORDINATION.md:34` records the same error class already caught once in the shops work. | Insert a real reduction of about 8:1 between the line shaft and the cam shaft — e.g. a countershaft carrying a 0.30 m driven pulley and a 1.20 m driver down to a 0.75 m cam pulley — and name it in the component `form`. Alternatively drop to two wipers and state ~120-140 blows/min, which is also truer to a small tilt hammer. The line-shaft pulley must be the *small* one of each pair. |

### Major

| id | lens | evidence | required correction |
|---|---|---|---|
| **press_g3** | 1 numbers | Main cylinder 1.20 m bore × 2.0 m stroke in "about four seconds" = 0.57 m³/s. Through the stated **0.10 m** seamless main that is **72 m/s** oil velocity; hydraulic pressure lines run at 4-8 m/s. Separately, 1500 t on a 1.20 m ram implies only ~130 bar, low for a 1950-75 oil press (210-320 bar). | Add a **prefill (filling) tank with its large prefill valve on the crown** — this is how real four-column presses take the fast approach, and it is a visible component that earns its place. Keep 0.10/0.05 m lines for the pull-backs, controls and the pressing stroke, and size the accumulator-to-cylinder main at about 0.35 m. Either state the working pressure (~130 bar) or shrink the ram to ~0.80 m at 300 bar. |
| **press_g4** | 1 numbers | Wire-wound vessel 1.6 m OD on a **1.0 × 2.0 m bore** at 1000 bar leaves a 0.30 m wall (wall/bore = 0.3). ASEA/Quintus practice is roughly wall ≈ bore. The closure end load on a 1.0 m bore at 1000 bar is ~78 MN (8000 t) through two 0.5 m yoke columns. | Keep the 1.6 m OD, the 2.6 m pit and the 2.6 × 2.2 m yoke, and **reduce the bore to about 0.6 × 2.0 m**; closure plugs become 0.6 m. Bore 0.6 m matches a real QIH-class unit at this vessel size and brings the yoke load to ~28 MN. |
| **joining_g1** | 1 numbers | A 0.18 m riveter cylinder needs ~100 bar (Tweddell ran 700-1500 psi) for a 25-30 t closing force. A **0.25 m** accumulator ram at 100 bar must carry ~50 t. A 1.1 m case inside a 4.40 m frame with 1.2 m of travel holds at most ~2.8 m³ ≈ 20 t of cast iron ⇒ ~40 bar ⇒ ~10 t at the riveter. Under half what closes a rivet. | Cut the accumulator ram to about **0.12 m** and state the weight case as ~1.1 m across × 2.2 m of cast-iron rings (~12 t), giving ~104 bar. Real Tweddell rams were 0.10-0.20 m; the number is the only thing wrong. |
| **joining_g1-g4** | 1 circuit | The ladder has **no waste port** while Press and Machine Tool both carry `scrap_out`. `joining_g3` names "a 0.3 m slag tin" and "a stub rack" and its own `open_questions` admits "nothing empties" them — an open end under Lens 1 and against DESIGN-RULES §2 "separate feed, product and waste paths". `joining_g2` produces heavy scale and burnt borax with no path at all. | Add **`scrap_out`, south `[3,2]`, bulk, 0.80 m, carrying `waste_metal`/`scrap`** to all four rungs (clear of the relocated `mechanical_in` at south `[1,2]`), with a hopper and a 35° covered chute as the sibling ladders have. G1 takes drifted punchings and cut rivet stubs, G2 scale and spent flux, G3 slag and electrode stubs, G4 stripped fixtures. On-pad tins are not a credible answer for G2 and G3. |
| **joining_g2** | 3 progression | G1 and G2 are both TL2, so material era cannot separate them, and the rule needs two of three. G2's `hero` is the **twin welding hearth block** — the same element as G1's rivet hearth, at the same headline dimension (2.6 m). Accent count moves 2→3 entries. The thing that actually makes G2 a different machine, the alligator lever hammer, is component 4. | Make the **alligator lever hammer the hero** (2.2 m hinged jaw, heavy pivot, belt and crank, sitting on the pad) and demote the twin hearth to the supporting mass carrying the tall flue. That gives a genuinely different hero scale and silhouette from a 2.6 m C-frame hanging off a jib, and matches what `differs_from_previous` already argues. |
| **machine_tool_g3** | 2 count | 10 entries at TL4, but "Machine drives, cable trays and isolators" is a cable tray, three isolator boxes and a hydraulic power unit — fittings and one machine's own sub-assembly, exactly what DESIGN-RULES §2 says to group into the assembly they belong to. "Wheel guards, dressing rig and wheel store" likewise splits guards off the two machines they bolt to. | Put the hydraulic power unit inside **Cylindrical grinder**, drop the tray and isolators to the `accents` list (`cable_black` already covers them), and move the two wheel guards onto their machines, leaving the balancing stand and wheel store as one entry. Lands at **8**. |
| **machine_tool_g3, joining_g3** | 3 contract | Both drop `mechanical_in` with a sound `contract_delta`, but neither raises the player-facing consequence. Only `press_g1` and `press_g3` ask the owner whether a shaft line laid to feed G1/G2 should dead-end or keep a dummy coupling. The owner will answer that question once and rule for one ladder. | Add the same `open_questions` entry to `machine_tool_g3` and `joining_g3`, naming the other two ladders, so the three are decided together. Note for the owner: the installed Rolling Mill G2/G3 and Drawing & Extrusion G2/G3 solved this by swapping `mechanical_in` for an `electricity_in` port at the same offset (`tools/candidates/forming.json`) — which the current no-electricity-ports rule forbids, so those candidates, not these briefs, are the ones out of step. |
| **machine_tool_g4, joining_g4** | 3 owner rule | Owner rule allows "a small TL5 HMI pane". `machine_tool_g4` carries **three** screen-bearing surfaces: the swing-arm pendant keypad, a "small recipe panel" on the cabinet row, and a "small readout head" on the metrology column. `joining_g4` carries two (cabinet recipe panel + "small readout panel at 1.4 m" on the pumping stack). `press_g4` carries one and is fine. | On the direct question asked: **the swing-arm pendant is machine furniture and should stay** — every five-axis machine has one, it is on the door post at working height, and it is not a seated station or a screen wall. What tips the pad over is the second and third pane. Keep the pendant, make the `machine_tool_g4` cabinet-row door a lamp cluster and selector switches, and make the metrology head a dial comparator. In `joining_g4` keep the cabinet recipe panel and make the pump gauge cluster dial gauges only. |

### Minor

| id | evidence | correction |
|---|---|---|
| press_g1 | `moving_groups.Helve`: "tips about 9 degrees so the head rises 0.45 m". Trunnion at x +0.4, head at x −1.0 ⇒ 1.4 m arm; 9° gives 0.22 m. | Use ~19°, or state the rise as 0.22 m and adjust `form` ("head lifts from 0.75 m to 1.20 m"). |
| press_g4 | `real_world` "as built from the 1980s"; TL5 era is "modern automated, 1990 on" (`context.json` → `tech_levels`). | "as built from about 1990" — the brief already names Avure (1998) and Quintus Technologies, both in band. |
| joining_g3 | `real_world` "about 1935-1950"; TL3 is 1880-1940. | Tighten to "about 1930-1940" and lean on the 1933 Procedure Handbook and Union Melt's 1935-40 introduction, both already cited. |
| joining_g2 | `differs_from_previous`: "accent count goes from two brass items to four". G1 lists 5 brass items in 2 entries; G2 lists 6 in 3. | Restate as two accent entries to three, and name the items honestly. |
| joining_g3 | "a covered cable trench 0.3 m wide **running north** from the welding sets" — sets at z −2.0 m on a raft reaching z −2.8 m, so the trench runs to the pad edge, against "no cables to the edge". | Run the trench east-west between the sets and the machines and delete "running north". |
| machine_tool_g1 | Lathe bed top 1.10 m plus half of the 0.55 m swing puts the spindle axis at ~1.375 m; engine-lathe centre height is 1.0-1.2 m. | Drop the brick plinth to 0.15 m or the bed top to 0.85 m. |

## Component counts

| module | count | TL / grade | judgement |
|---|---|---|---|
| press_g1 | 9 | TL2 G1 | **right** — every entry is a machine or a path; forge, helve, Oliver, drive, trim, scale all present |
| press_g2 | 10 | TL3 G2 | **right**, at the TL3 ceiling. No merges needed; die set and rack are already one entry |
| press_g3 | 11 | TL4 G3 | **right — earned.** The overage is the power pack, accumulators, rail manipulator, die-change car and guarding/stack light: the things that make the rung post-war, not more fittings. If a count is wanted, fold "Main cylinder and pull-back cylinders" into "Press frame" (a builder places the press as one machine) → 10. Adding the prefill tank (major above) belongs inside the cylinder or power-pack entry, not as a twelfth |
| press_g4 | 11 | TL5 G4 | **right — earned.** Robot loader, glazed guards and light curtains, gas compressor/recovery skid and storage rack are exactly the owner's worked example. Optional merge: "Closures, seal rings and closure hoist" into the vessel entry → 10 |
| machine_tool_g1 | 9 | TL2 G1 | **right** — lathe, drill, shaft, guards, suds, swarf, tables, tooling. Nothing scenic |
| machine_tool_g2 | 10 | TL3 G2 | **right**, at the ceiling. Jib crane earns its slot as the tall element |
| machine_tool_g3 | 10 | TL4 G3 | **padded** — see major above. Merge to 8 |
| machine_tool_g4 | 10 | TL5 G4 | **right**, borderline. "Tool magazine and changer arm" bolts to the enclosure and could merge into the machining centre → 9; keep it if the magazine drum is wanted as a separate silhouette |
| joining_g1 | 8 | TL2 G1 | **right** for count. Adding the scrap hopper and chute (major above) takes it to 9 |
| joining_g2 | 9 | TL2 G2 | **right**. If the scrap path pushes it to 10, fold the water butt into "Scarfing anvils, swage block and tong racks" |
| joining_g3 | 10 | TL3 G3 | **right**, at the ceiling. "Screens, curtains and the hand welding bay" carries some scenery (stool, helmet rack) inside one entry, which the rules allow. The scrap path replaces the slag tin inside "Chipping bench…" — no new entry needed |
| joining_g4 | 11 | TL5 G4 | **right — earned.** Robot arm, pumping stack, quench blower and gas rack, glazed guarding: all rung-defining. Weakest entry is "Out-feed table, leak-test bench and stillage", but leak testing is a real process step |

One module padded, one borderline. None thin.

## Checks performed

- Read all 12 briefs in full in `briefs/forming_a.md`, and `briefs/forming_a.json` for `contract_delta`, `accent_waivers` and exact port offsets.
- Traced every `circuits` line port-to-port in all 12. Validated every port class, height and tile index against
  `context.json` → `port_classes` and each footprint; all heights are the class tier and all tile indices are in range.
- Machine-checked every `materials` name against `context.json` → `materials` and every `carries` good against
  `goods`: **no invalid names in any of the 12**.
- Checked paint share and required accent against `context.json` → `tech_levels` for all 12: all inside band,
  all carrying the level's required accent (brass / cable_black / safety_yellow / led_teal). No `accent_waivers` needed
  or claimed.
- Checked `real_world` era against each `tech_levels` band (two misses, minor above); checked each named maker
  and handbook actually describes the machine claimed (Chambersburg, Beche, Davy/United, Erie, ASEA Quintus,
  Whitworth, Sellers, Brown & Sharpe, Cincinnati, Churchill, Landis, Jones & Shipman, Mazak, DMG Mori, Sodick,
  Tweddell/Fielding & Platt, Fairbairn, Lincoln, Ipsen, Seco/Warwick — all correct for their rung).
- Worked the arithmetic on: the helve throw and cam train; the board hammer's board travel against `height_max`;
  the press's ram flow against its pipe bore; the HIP vessel's wall/bore and closure end load; the riveter's
  accumulator weight against its ram area. Checked the board hammer's friction-roll surface speed off a 120 rpm
  coupling (≈2.8 m/s — correct, no finding).
- Compared docking claims against `tools/candidates/forming.json` (Rolling Mill `product_out` east `[5,1]` 0.8 m
  palletized — the claim is right; Drawing & Extrusion; the legacy `electricity_in` on G2/G3) and
  `tools/candidates/shops.json` (Assembly `parts_in` west `[0,1]` 0.8 m on a `[6,4]` — aligns on row 1).
- Compared against `context.json` → `installed_contracts` for Burner G1-G4, Shaft: Tee, Coolant Valve,
  Rudimentary Exhaust and Exhaust Chimneys, and ran the adjacency geometry for each docked neighbour.
- Cross-checked the ladders against `docs/design/buildings-and-modules.md:129-134` (all three ladder shapes match
  the design doc) and line 306 (Machine shop = Machine Tool + Press + Rolling Mill + Tool — `press_g1`'s role
  statement is correct). Checked the 120 rpm shaft standard at `modules-1/BRIEF.md:34`.
- Could not verify whether conveyors, chutes and exhaust ducts are tile runs or require an abutting module.
  The two critical adjacency findings are written to hold under either reading, because heat is documented as
  touching-modules-only and mechanical is a half coupling.
- Checked the owner "never" list: no roofs, no fire equipment, no electricity ports, no red on heat pipework,
  no yellow inside 1 m of a port in any of the 12.

## What works and must be kept

- The anvil-pit isolation on `press_g1` and `press_g2` — the brief knows the blow must not reach the line-shaft posts.
- `press_g3`'s and `joining_g4`'s `contract_delta` reasoning: the *machine* justifies the dropped port, stated in one sentence.
- The honesty of `machine_tool_g3` ("no exhaust port: the volume is small and the duct terminates in its own cowl")
  and of `joining_g3` admitting its own unemptied slag tin. Reviewers should not have to find those.
- `joining_g2`'s proving lever — a process step that is also a moving group and a silhouette. Best single idea in the group.
- Every `efficiency_story` is a real physical mechanism (constant blow rate, die-controlled metal flow, slow
  deformation reaching the centre, isostatic pore closure, indexed teeth, self-sharpening grit, capillary fill).
  Not one of them says "bigger".
