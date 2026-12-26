> **Status: design intent.** This is the owner's direction for the two-map structure (the Valley and Expedition Zones) and Communications as a control mechanic. It is guiding, not exhaustive, and not a record of what is implemented: the game's JSON catalogs in `data/catalog/` and the per-asset docs in `docs/` describe what exists in the game. Follow this document when designing new content, and extend it as the design grows.

# Expeditions & Communications — Design Note

Two framing concepts that sit outside the goods catalogue. The first defines where the game happens; the second defines how much control the player has over the part of it they cannot see.

---

## 1. Two-map structure

### The Valley — the home map
Persistent, owned, built. Everything in the goods catalogue is produced here. Pollution accumulates here, settlers live here, and the industrial graph is laid out here.

### Expedition Zones — the away maps
Temporary, contested, extractive. The player sends people out; what comes back is goods, knowledge, people, and consequences.

Four things expeditions provide, in rough order of appearance:

**Refugees.** The main source of industrial knowledge, as established in the settler design. Rescued rather than spawned — someone has to go get them.

**Scavenger contact.** Hostile-by-default groups already picking over the same ruins. Killing them, trading with them, or absorbing them are three different outcomes.

**Long-term deposits.** Not the small caches of the early game but seams, fields and sites that require **rebuilding infrastructure on the expedition map** to exploit — a mine that needs a railhead, a quarry that needs a road. These become semi-permanent outposts feeding the valley.

**Organised forces.** Armed groups with weapons comparable to the player's own, but no fixed base. They cannot be besieged; they can only be met, avoided, or negotiated with.

### The coupling: expeditions write the home map's future
This is the load-bearing idea. Everyone the player meets out there eventually arrives in the valley, and **how they arrive is determined by what happened in the expedition zone.**

| Encounter | Handled well | Handled badly |
|---|---|---|
| Scavengers | Absorbed as refugees with salvage skills | Return as raiders who know your layout |
| Refugees | Screened, settled, contribute knowledge | Unscreened — agitate, spread disease, destabilise |
| Organised force | Deterred, traded with, allied | **Invades the valley** and causes structural damage, not just theft |

The distinction that matters: a raid steals from a storehouse, an invasion destroys buildings, kills settlers and sets the industrial graph back years. The player should be able to see that difference coming, and the warning should come from the expedition map.

**Screening is the interesting verb.** Refugees carry knowledge *and* risk. Filtering them in the expedition zone — before they reach the settlement — is cheaper than dealing with the consequences later, but filtering costs time, people and the chance that you turn away the one chemist you needed. That tension is the same one already established for settler knowledge: the thing you most need arrives attached to the thing most likely to hurt you.

---

## 2. Expedition map interactions

A deliberately small verb set. The expedition layer should be legible in a minute, because the depth of the game lives in the valley.

### The four interaction types

**1. Army control — attack, defend, patrol**
Simplified RTS. No base building, no unit production on the map: you bring what you bring. *Patrol* is the important third verb, because it is how the player holds ground without watching it — assign a squad to a route and they intercept what crosses it.

**2. Miniquests — repair to access**
Small engineering objectives that open the map rather than reward loot directly.
- Repair a bridge → reach the far bank
- Clear a tunnel or landslide → reach the next zone
- Repair a rail line → permanent logistics link to the valley
- Restore a pump or generator → make a site workable

These consume **goods shipped from the valley**, which is the key design property: expeditions cost materials, not just people. A bridge needs Frame G2 and Fastener G2; a rail line needs Rail, sleepers and Construction Equipment G2. The valley's industry is what makes the map open up.

**3. Major objectives — clear and assault**
- *Clear the area* — remove scavenger presence, which is what converts a zone from contested to workable
- *Assault a camp* — organised forces with a fixed minibase. Unlike the roaming groups, these can be besieged, and taking one removes a specific future threat to the valley

**4. Site restoration — the payoff**
The verb that converts an expedition map from extractive to productive. Each major site is a multi-stage repair project with a distinct reward.

| Site | Requires | Provides |
|---|---|---|
| **Military base** | Construction Equipment G2, Armour G2, Frame G2 | Weapons and munitions caches, a fortified forward position, training for troops |
| **Airfield** | Construction Equipment G2-3, Concrete, Fuel | Flying Vehicles G2 operations, rapid response, long-range reconnaissance |
| **Train station and line** | Rail, Construction Equipment G2, Comms G2 (signalling) | **Bulk logistics to the valley** — the only way to move heavy goods at scale |
| **Large industrial facility** | Construction Equipment G3, Equipment goods, Comms G2+ | Remote production feeding the valley; often the only site for a particular deposit |
| **Oil platform** | Comms G3, Construction Equipment G3, Vessel G4 | Crude at volume, offshore |
| **Mountain base / relay** | Comms G3, Construction Equipment G2 | Hydro head, radio relay extending Comms range, high-altitude deposits |

### Interaction verbs unlock with Comms grade
The verb set itself is gated, which makes the Comms ladder a progression of *what the player is allowed to do*, not only of fidelity:

| Comms | Available verbs |
|---|---|
| G1 | Objectives only. Set a goal, receive a result. No live control, no patrol routes |
| G2 | Group attack / defend / patrol. Miniquests. Site restoration on connected sites |
| G3 | Individual unit control. Camp assaults. Offshore and mountain sites |
| G4 | Multi-party coordinated operations, off-map assets |

### Holding costs — the pressure that keeps this from being free
Three mechanics stop site restoration being a pure gain:

**Garrison.** A held site needs people who are therefore not in the valley. Labour is the scarcest resource in the game, so every outpost is a standing tax on industry.

**Decay and retaking.** An unfortified, ungarrisoned site degrades and can be reoccupied. Taking ground is cheap; holding it is not.

**Supply lines cut both ways.** A repaired rail line moves ore to the valley — and gives an organised force a fast route *in*. A restored airfield is a landing site for someone else. The infrastructure the player builds abroad is infrastructure an enemy can capture, which is the strongest argument for fortification being a separate, ongoing cost rather than a one-time build.

*Design consequence: the player should sometimes choose to **not** repair something, or to demolish a bridge behind them. That decision only exists if infrastructure is genuinely bidirectional.*

---

## 3. Communications as a control mechanic

**Communications Equipment grade determines how much of the expedition the player can actually see and steer.** This makes it the most mechanically distinctive good in the catalogue: it does not produce anything, it changes the *interface*.

| G | Control level | What the player experiences |
|---|---|---|
| G1 Recovered — runner, field telephone | **Orders only** | Set a rough objective, send the party, receive a written result when they return. No visibility during |
| G2 Valve radio | **Group control** | Issue orders to squads mid-expedition; see coarse position and status; react to major events |
| G3 Solid-state radio | **Unit control** | Direct individual units in near real time; see the map as they see it |
| G4 Encrypted and networked | **Full command** | Individual control, live intel, coordinated multi-party operations, off-map assets |

The progression is genuinely satisfying because the *same expedition* becomes a different kind of experience: a dice roll you interpret afterwards, then a situation you can influence, then a battle you can fight. It also means early expeditions are narrative — a report, a list of who came back — which suits a rebuilding setting far better than a tactical layer the player is not yet equipped to run.

### Comms as a range gate
Beyond control, Comms grade **unlocks expedition types by distance and terrain**:

| G | Unlocks |
|---|---|
| G1 | Neighbouring regions, adjacent valleys — anywhere a runner can return from |
| G2 | Regional — multi-day travel, outlying mines, distant settlements |
| G3 | **Offshore** (oil platforms, coastal industry) and **mountain** (high-altitude sites, hydro heads, radio relays) |
| G4 | Continental — anywhere with a relay, coordinated remote operations |

This is the justification for offshore oil and mountain bases as mid-to-late content: you cannot operate a site you cannot talk to.

### Comms as a transport gate
Higher-grade transport needs signalling, not just track and engines:
- **Rail** beyond a single line needs G2 — block signalling, dispatching, collision avoidance
- **Air** needs G3 — navigation, weather, coordination
- **Long-haul shipping** needs G3 — position reporting, port coordination

This ties the Communications ladder to the vehicle ladders already in the catalogue, and gives a reason to build radio before the player has any military need for it.

---

## 4. Why these two concepts reinforce each other

- **Expeditions generate the pressure; comms determine the agency.** A settlement with G1 comms experiences the world as a series of things that happen to it. With G3 it experiences the world as something it acts upon
- **Both scale with industry rather than with a tech tree.** Comms grade comes from the electronics chain; expedition reach comes from vehicles, fuel and food. Neither is unlocked, both are built
- **The valley's safety is earned abroad.** The player cannot fortify their way out of a badly handled expedition zone — the consequences arrive as people, and people walk through gates
- **Optics and Communications are the two goods that pay off both militarily and civilially**, so investing in them is never wasted if the raiders never come

---

## 5. Open questions
- Does the expedition map persist between visits, or regenerate? Persistent outposts argue for persistence, one-off raids argue against
- Can the player lose an outpost on an expedition map, and does that feed back as an organised force gaining a base?
- Should refugee screening be a skill check against a settler's own domain (a doctor spots illness, a soldier spots infiltrators), or a time-and-resource cost?
- How does the player learn the difference between "raid incoming" and "invasion incoming" early enough to act on it?
- How many expedition maps can be active at once? A hard cap forces prioritisation; no cap turns the game into logistics sprawl
- Can a captured outpost be retaken by the player, or is loss permanent for that map?
- Does patrol resolve automatically, or does an intercepted threat pull the player into the map?

## 6. Leadership and Negotiation

### Available in the settlement

Leadership and Negotiation belong to individual settlers. Staffed watchtowers attract specialists. The first group includes a leader and a negotiator. Their ranks appear in the roster and the settler inspector. [Practical work skills](../settlement-systems.md#practical-skills) progress through L5. Recruits can bring Leadership and Negotiation. Settlers also learn through [field expeditions and successful negotiations](expedition-skills.md).

After claiming the Southwest, use its substation to appoint, replace or relieve a lieutenant. One living appointee provides 5% faster construction per Leadership level, capped at 25%, within that region. The appointment survives a save. It does not consume a worker slot or change regional ownership.

A spotted bandit can be persuaded to withdraw by an eligible negotiator within 25 m. The inspector chooses the nearest qualified settler and displays the required level. A group of 1–3 attackers requires L1, 4–6 requires L2, and larger groups require L3. Negotiation resolves one bandit at a time. A departure gives no kill credit or loot. The current attacker spawner is a debug command. The speaker, their expedition and living witnesses within 10 m of the bandit each earn one Negotiation success.

Open Regions to send a party from the Valley to the Southwest. The first arrival gives each member one success and opens a refugee encounter. Strikes and breakaways arise inside the settlement. Use the affected settler’s inspector to negotiate. Individual ruins remain available for surveys, salvage and manual recovery.

### Planned expedition and faction interactions

| Assignment or encounter | Skill | Intended effect |
|---|---|---|
| Expedition commander | Leadership | Apply the command rate to field objectives such as restoring access to a site. Communications equipment still determines which orders can be changed. |
| Regional lieutenant | Leadership | Direct work in the assigned region. Future autonomy decisions should account for the appointed leader. |
| Temporary base manager | Leadership | Coordinate local restoration at an off-map military base or power plant. Use the manager assigned to that site while the expedition is away. |
| Autonomy dispute | Negotiation | Discuss terms with the region before it breaks away. |
| Breakaway faction or rebels | Negotiation | Offer a negotiated settlement or ceasefire. |
| Bandits | Negotiation | Allow an envoy to de-escalate an encounter before or during a fight. |

The planned systems can use the same command rate and negotiation skill checks as the settlement. Expedition maps, temporary base management, political factions and autonomy events remain future work.
