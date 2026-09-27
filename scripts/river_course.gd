extends RefCounted
## Shapes of the map's rivers, shared by the map generator (gameplay water tiles), the
## terrain (banks and valleys) and the water field (the visual continuation beyond the
## map). Pure functions of tile rows and world positions; no state.

## Last (east) water column of the floodplain river on tile row y. The east bank keeps
## the original course; rows beyond the map continue the same curves into the hills.
static func main_right(y:int) -> int:
	if y<0: return 26-roundi(sin(float(y)*0.12)*1.5)
	if y>99: return main_right(99)-roundi(sin((y-99.5)*0.12)*1.5)
	return 26+roundi(sin(y*0.075)*5)

## Water columns of the floodplain river on tile row y: wide where the channel swings
## west into its outer bank, narrow at the opposite bends, and exactly four (bridgeable)
## around the starting bridge and the river fishing site.
static func main_width(y:int) -> int:
	return clampi(roundi(_main_width(float(y))),3,7)

## First (west) water column of the floodplain river on tile row y. A row never sticks
## out past both of its neighbours, so the bank has no one-tile notches or spurs.
static func main_left(y:int) -> int:
	var here:=_main_left(y)
	var neighbours:=Vector2i(_main_left(y-1),_main_left(y+1))
	return mini(clampi(here,mini(neighbours.x,neighbours.y),maxi(neighbours.x,neighbours.y)),main_right(y)-2)

static func _main_left(y:int) -> int:
	return main_right(y)-main_width(y)+1

static func main_span(y:int) -> Vector2i:
	return Vector2i(main_left(y),main_right(y))

static func _main_width(y:float) -> float:
	var width:=4.5-1.7*sin(y*0.075)+0.8*sin(y*0.23+1.7)
	return lerpf(width,4.0,1.0-smoothstep(6.0,13.0,absf(y-50.0)))

## Centre (world x, metres) of the floodplain river at world z, following the same
## curves without the tiles' one-column steps; valleys and scenery banks use it.
static func main_centre(z:float) -> float:
	var y:=z*0.5-0.5
	var east:float # east edge of the water, in tiles
	if y<0.0: east=27.0-sin(y*0.12)*1.5
	elif y>99.0: east=main_right(99)+1.0-sin((y-99.5)*0.12)*1.5
	else: east=27.0+sin(y*0.075)*5.0
	return east*2.0-main_half_width(z)

## Half the water width (metres) of the floodplain river at world z, without tile steps.
static func main_half_width(z:float) -> float:
	return clampf(_main_width(z*0.5-0.5),3.0,7.0)
