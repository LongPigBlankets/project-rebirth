# Debug cheats

Open the terminal with **F12** or the bottom-bar Terminal button. Enter `help`
to see the available commands. The simulation pauses while the terminal is open.

```
unlock all
add hematite
add wood 5
add basic_tools 5
add Basic Tools 5
add "Cooked Mushrooms" 10
spawn settler
spawn settler 10
spawn wheelbarrow
spawn enemies
spawn enemies 10
steel mill
```

`add <good ID or catalogue name> [quantity]` defaults to one item. IDs and names
are case-insensitive; spaces, underscores and hyphens are interchangeable.
Quantity must be a positive integer, no more than 1,000,000 per command.
Invalid names, ambiguous names, malformed quantities and unknown commands
return an error without changing inventory. No shell or expression evaluation.

Goods spawn as one loose pickup pile just in front of the first usable tent,
following its rotation. With no usable tent/front location, placement falls
back to dry ground beside a usable bridge, preferring the camp-side approach.
Nearby walkable tiles are checked when the preferred tile is blocked. Piles
never spawn inside buildings, in water or on an inaccessible island. If neither
site has a valid position, the command reports an error. Repeated grants of the
same good at the same spot merge into the pile.

Right-click the pile with a selected settler to take up to two units and wait
for another order. Right-click Storage to deliver. Idle haulers also collect
these piles when storage is available. Explicit cheat piles permit pickup of
any physical catalogue good, without changing normal extraction or research permissions.
Heat stays in connected buildings. Carbon can be spawned and hauled as loose powder.
The pile/cargo marker survives save/load, and is cleared when hands are emptied.

Grants count toward owned inventory, but not production, consumption or research
milestones. Spawning a good such as Motorised Cart creates a stock item, not a
deployed building or vehicle. Use the normal construction recipe to create those.

`spawn wheelbarrow` places a six-unit wheelbarrow near a tent or bridge. Assign a settler to push it. It needs no fuel.

`spawn settler [count]` creates ordinary, idle settlers with full food, water and
rest. Count defaults to one; the maximum is 100 per command to prevent accidental
population explosions. Positions are distinct, reachable dry tiles near the
tent or bridge, clear of existing people, carts and entrances. If the entire
group cannot fit, nobody is spawned. Invalid counts do not consume IDs or change
population. New people receive unique IDs, appear in the roster and world, and
survive save/load; the cheat does not grant resources, research or skills.

`spawn enemies [count]` creates unarmed attackers on reachable, unoccupied land
at the map edge. Default 1; maximum 100. Each has 100 combat HP, 1 damage, body-contact
reach, and one attack per in-game minute. They approach the camp and attack settlers
or obstructing buildings. Invalid counts do not spawn a partial group.
Attackers appear once spotted (25m by an outdoor settler, or 200m by a manned
Watchtower); spotting selects 1× speed, the slowest level. If paused, the game stays
paused and resumes at 1×. The terminal still pauses the simulation until closed.

`steel mill` builds the complete documented steelworks in the open
(`enclosures.md`), with a Heat Source and a Exhaust Chimney against the furnace, a Rolling Mill against the casting wheel, set to Rebar, and a Water Wheel, a Magnetic
Generator and Power Poles for its Ventilation (`power-lines.md`) if a river bank lies within 240 m. It needs Steelmaking (`unlock all`
grants it) and costs nothing. It builds at the documented site when that is
clear, otherwise on the nearest clear, dry, level ground within 100 tiles, and
reports an error, building nothing, if there is none. The mill needs workers
like any other.
