extends RefCounted
## Ruins and wrecks around the repairable sites, outside the valley.
## They use the same surveys, dismantling and loading as every other ruin.
const Restoration:=preload("res://scripts/restoration.gd")
const STOREHOUSE:=83

## The works sent its machines here on the last belt. The roof came down on
## them. The rack servers and servo hydraulics cannot be made without others of
## their kind, so this is a way into both. Quantities are provisional.
const FINISHED:={"engine@3":2,"motor@3":3,"compressor@3":1,"hydraulic_equipment@4":2,"computers@3":2,"tool@4":4}
const RUBBLE:={"scrap":180,"alloy_scrap":45,"e_waste":90,"broken_glass":25,"salvaged_plastic":20}

# Kind, corner in metres from the middle of the mine yard, tiles covered,
# heading in degrees from north to south, side to work from, burnt out.
const WRECKS:={
	100:["lorry",Vector2(-16,-41),Vector2i(8,2),94,Vector2i.DOWN,true],
	101:["car",Vector2(-52,2),Vector2i(2,3),14,Vector2i.RIGHT,true],
	102:["pickup",Vector2(-26,38),Vector2i(3,2),76,Vector2i.UP,true],
	103:["lorry",Vector2(4,56),Vector2i(2,8),4,Vector2i.LEFT,false],
	104:["car",Vector2(76,138),Vector2i(3,2),-72,Vector2i.UP,false],
	105:["car",Vector2(76,1),Vector2i(3,2),100,Vector2i.DOWN,true],
	106:["car",Vector2(100,18),Vector2i(2,3),-28,Vector2i.LEFT,false],
}
# North-west corner in metres from the power station. Leave the diagonal
# between (24,6) and (52,43) open for the fallen stack.
const POWER_WRECKS:={
	1010:["car",Vector2(-54,-52),Vector2i(2,3),8,Vector2i.DOWN,true],
	1011:["car",Vector2(-48,-52),Vector2i(2,3),-5,Vector2i.DOWN,false],
	1012:["car",Vector2(-36,-52),Vector2i(2,3),14,Vector2i.DOWN,true],
	1013:["car",Vector2(-40,-20),Vector2i(3,2),68,Vector2i.UP,true],
	1014:["car",Vector2(-54,10),Vector2i(2,3),-14,Vector2i.DOWN,false],
	1015:["car",Vector2(-48,10),Vector2i(2,3),2,Vector2i.DOWN,true],
	1016:["car",Vector2(-36,32),Vector2i(2,3),38,Vector2i.RIGHT,true],
	1017:["car",Vector2(-44,46),Vector2i(3,2),92,Vector2i.UP,false],
	1018:["car",Vector2(46,8),Vector2i(2,3),-4,Vector2i.DOWN,true],
	1019:["car",Vector2(52,8),Vector2i(2,3),9,Vector2i.DOWN,false],
	1020:["car",Vector2(28,48),Vector2i(3,2),71,Vector2i.UP,true],
}
const HEIGHT:={"car":1.61,"pickup":2.05,"lorry":4.1}

static func storehouse_area() -> Rect2i:
	var works:Dictionary=Restoration.SITES.works
	return Rect2i(works.area.position+works.storehouse,Vector2i(6,6))

static func lots() -> Dictionary:
	return {STOREHOUSE:{"name":"Collapsed storehouse","area":storehouse_area(),"door":3,"height":5.7,"model":28}}

static func sections() -> Dictionary:
	var area:=storehouse_area()
	return {STOREHOUSE:{"id":STOREHOUSE,"title":"collapsed storehouse","area":area,"overgrowth":true,
		"lane":Rect2i(area.position+Vector2i(3,6),Vector2i(1,6)),"doors":{"dispatch":1,"rubble":4},
		"titles":{"dispatch":"Dispatch floor","rubble":"Fallen roof"},
		"stock":{"dispatch":FINISHED,"rubble":RUBBLE},
		"inventory":"store_83_stock","surveys":"store_83_surveyed"}}

static func wreck(id:int,parts:Dictionary) -> Dictionary:
	var valley:=POWER_WRECKS.has(id)
	var spec:Array=POWER_WRECKS[id] if valley else WRECKS[id]
	var kind:String=spec[0]
	var size:Vector2i=spec[2]
	var side:Vector2i=spec[4]
	var centre:=Restoration.Valley.CENTRE if valley else Restoration._tile(Vector2(-3820,8384),Vector2i.ZERO)
	var area:=Rect2i(centre+Vector2i(spec[1])/2,size)
	var access:=size/2
	var axis:=0 if side.x!=0 else 1
	access[axis]=-1 if side[axis]<0 else size[axis]
	var title:="abandoned "+kind
	return {"id":id,"wreck":kind,"roadside":true,"name":title.capitalize(),"title":title,"area":area,
		"height":HEIGHT[kind],"yaw":deg_to_rad(spec[3]),"burnt":spec[5],
		"doors":{"vehicle":access},"dock":area.position+access+side*2,
		"titles":{"vehicle":"Vehicle"},"stock":{"vehicle":parts},"inventory":"stock","surveys":"surveyed"}
