extends RefCounted
## Optional visual attachment on a finished bunker or G3 lookout. Stored with the building,
## so rotating or deleting a length needs no separate map object or tile.
const KEY := "automated_turret"
const MANNED_KEY := "manned_turret"
const MANNED_TOWER := "watchtower_g3"

static func supports(kind: String) -> bool:
	return kind in ["fortification_g4", "fortification_g4_tower", MANNED_TOWER]

static func occupied(b) -> bool:
	# G3 ships occupied, including towers in saves made before the slot was added.
	if b.kind == MANNED_TOWER:
		return b.stats.get(MANNED_KEY, true) == true
	return b.stats.get(KEY, false) == true

static func change(b, install: bool) -> String:
	if b == null or not supports(b.kind):
		return "Select a G4 bunker or G3 watchtower."
	if b.hp <= 0:
		return "This building has been destroyed."
	if b.under_construction:
		return "Finish construction first."
	if install == occupied(b):
		return "The slot is already occupied." if install else "The slot is already empty."
	if b.kind == MANNED_TOWER:
		b.stats[MANNED_KEY] = install
	elif install:
		b.stats[KEY] = true
	else:
		b.stats.erase(KEY)
	return ""
