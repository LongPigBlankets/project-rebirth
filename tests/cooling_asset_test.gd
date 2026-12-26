extends SceneTree
## The grade 1 Cooling Station: its size and triangle counts, its ports, and that every ingot rides on something the whole way
## (tools/blender/cooling_ubend_builder.py, scripts/cooling_ubend_model.gd, shaders/cooling_ingots.gdshader).
const Factory=preload("res://scripts/steel_factory.gd")
const Model=preload("res://scripts/cooling_ubend_model.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const LIMIT:={"near":62000,"medium":24500,"far":11000}
const LONG:=.365
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create("cooling"); var other:=Factory.create("cooling"); var row:Dictionary=Definitions.BUILDING_TYPES.cooling
	expect(model!=null and model.get_script()==Model,"The U-bend station is the model")
	if model==null or model.get_script()!=Model: quit(1); return
	expect(DataSchema.vector2i_value(row.footprint)==Vector2i(7,11),"On 14 by 22 m"); expect(row.worker_slots==2,"Two may work there")
	figures(model,other); ports(model,row); path(); shader(); motion(model,other)
	model.free(); other.free()
	print("COOLING_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func figures(model:Node3D,other:Node3D) -> void:
	for level in LIMIT:
		var total:int=model.ingots.multimesh.instance_count*model.ingots.multimesh.mesh.get_faces().size()/3
		for mesh in model.find_children("*_"+level,"MeshInstance3D",true,false):
			if mesh.get_parent().visible: total+=mesh.mesh.get_faces().size()/3
			expect(mesh.visibility_range_begin==Factory.RANGES["Steel_"+level].x and mesh.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Shown at the right distance: "+mesh.name)
		print("COOLING ",level," ",total); expect(total<LIMIT[level],"%s has %d triangles, ingots and all"%[level,total])
		var part:MeshInstance3D=model.find_child("Steel_"+level,true,false); expect(part.mesh==other.find_child("Steel_"+level,true,false).mesh,"Shared mesh")
		var b:AABB=part.get_aabb(); expect(b.position.x>=-7.001 and b.end.x<=7.001 and b.position.z>=-11.001 and b.end.z<=11.001 and b.position.y>=-.001 and b.size.x>13.9 and b.size.z>21.9,"It fills its plot and stays on it: %s"%b)
		expect(b.end.y<9. and preload("res://scripts/building_height.gd").of("cooling")==9.,"Under 9 m: %.2f"%b.end.y)
	expect(model.ingots.multimesh==other.ingots.multimesh,"Stations share their ingots")
	expect(model.find_children("*","Light3D",true,false).is_empty() and not model.is_processing(),"No lights and no clock of its own")
	var one:AABB=model.ingots.multimesh.mesh.get_aabb(); expect(absf(one.size.x-.73)<.001 and absf(one.size.z-.285)<.001 and absf(one.size.y-.145)<.001,"An ingot is 0.73 x 0.28 x 0.15 m: %s"%one.size)
func ports(model:Node3D,row:Dictionary) -> void:
	expect(row.ports.size()==4,"Ingots in, steel out, coolant in and on")
	for port in row.ports:
		var mark:Node3D=model.find_child("Port_"+port.id,true,false); expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.01,"Port %s: %s, wanted %s"%[port.id,mark.position,Contract.position(port,row.footprint)])
	expect(absf(Model.place(0,1.,1.).x+Model.place(0,-1.,1.).x-4.)<.001 and is_equal_approx(Model.place(0,1.,1.).z,.8),"Ingots come in at the casting port, 0.8 m up")
	expect(absf(Model.bed(-11.)-.8)<.001,"And leave 0.8 m up")

## Followed over two rows' worth of time, every ingot stays in its lane, never passes through another, and never jumps.
func path() -> void:
	var last:={}; var lowest:=9.; var steps:=200
	for i in steps+1:
		var turn:=2.*i/steps
		if i==steps: turn=1.99999
		var rows:=[]; var there:={}
		for j in Model.ROWS:
			if turn+j-1.<0: continue
			for k in [-1.,1.]:
				var at:Vector3=Model.place(j,k,turn)
				if at.y<-11.2: continue
				rows.append([at,j,k]); lowest=minf(lowest,at.z)
				if last.has([j,k]): expect(at.distance_to(last[[j,k]])<.30,"No jump: row %d at %.2f, %s from %s"%[j,turn,at,last[[j,k]]])
				there[[j,k]]=at
				if at.x<-2.6 and (at.z<.421 or at.y<8.3): expect(absf(at.x-Model.BX)+LONG<1.65,"Between the bath's walls: %s"%at)
				if at.x<-2.6: expect(at.y<-1.7 or at.z>=.419,"On the bath's rollers")
				if at.x<-2.6 and absf(at.y+5.87)<.27: expect(at.z>1.17,"Over the bath's south wall: %s"%at)
				if at.x>-.05: expect(at.z>=.8 and absf(Vector2(at.x,at.y).distance_to(Vector2(Model.EAST,at.y) if at.y>Model.BEND else Vector2(.55,Model.BEND))-(.47 if at.y>Model.BEND else 1.45))<.5,"On the rollers")
		last=there
		if i%10==0:
			for a in rows.size():
				for b in range(a+1,mini(rows.size(),a+12)): # Boxes lying across x, except on the bend.
					var p:Vector3=rows[a][0]; var q:Vector3=rows[b][0]
					if minf(p.y,q.y)<Model.BEND+.3 and maxf(p.x,q.x)>-2.6: continue
					expect(absf(p.x-q.x)>.725 or absf(p.y-q.y)>.24 or absf(p.z-q.z)>.14,"Two ingots apart at %.2f: %s %s, rows %d %d"%[turn,p,q,rows[a][1],rows[b][1]])
	expect(absf(lowest-.42)<.001,"The bath's rollers are the lowest place")
	# After two rows everything stands where the row two before it stood.
	for j in range(2,Model.ROWS-2):
		for k in [-1.,1.]: expect(Model.place(j,k,1.9999999).distance_to(Model.place(j+2,k,0.))<.01,"The picture repeats, row %d: %s %s"%[j,Model.place(j,k,1.9999999),Model.place(j+2,k,0.)])
	expect(Model.place(Model.ROWS-1,1.,0.).y<-11.2,"There are enough rows to reach the edge: %.2f"%Model.place(Model.ROWS-1,1.,0.).y)

## The shader lays them with the same numbers.
func shader() -> void:
	var code:String=Model.Ingots.code
	for want in [["PITCH",Model.PITCH],["EAST",Model.EAST],["WEST",Model.WEST],["BEND",Model.BEND],["IN_Z",Model.IN_Z],["END_Z",Model.END_Z],["END_Y",Model.END_Y],["BX",Model.BX],["L1",Model.L1],["L2",Model.L2],["L3",Model.L3]]:
		var found:=RegEx.create_from_string("\\b%s = (-?[0-9.]+)"%want[0]).search(code); expect(found!=null and absf(float(found.get_string(1))-want[1])<.0001,"%s is the same in the shader"%want[0])

func motion(model:Node3D,other:Node3D) -> void:
	var before:=-1.
	for i in 49:
		model.sync_cooling(i/48.,20,true,true,true,true); expect(model.pose.rows>before,"The rollers only run forward"); before=model.pose.rows
		expect(model.parts.Spray.visible and model.parts.Spouts.visible,"Water runs while it works")
		var push:float=model.pose.push; expect(push<=.2401 and push>-1.2,"The pusher stays on its table")
		# Never pushes a pair before it stands on the table, and is gone before the next arrives.
		var t:=fposmod(model.pose.rows-Model.LAST,1.); expect(push>.2 or t>.05 and t<.65,"It is drawn back in time: %.2f at %.2f"%[push,t])
		expect(absf(model.parts.PumpRodSouth.position.y+model.parts.PumpRodNorth.position.y-2.*Model.PIVOT.y)<.001,"One pump rod rises as the other sinks")
		for id in ["PumpRodSouth","PumpRodNorth"]: expect(model.parts[id].position.y-.62>1.17 and model.parts[id].position.y-.62<1.69,"The rod's end stays in its cylinder")
	# The end of one batch is the beginning of the next.
	model.sync_cooling(1.,20,true,true,true,true); var a:Dictionary=model.pose.duplicate(); model.sync_cooling(0.,21,true,true,true,true); expect(a==model.pose,"No jump between batches"); model.sync_cooling(0.,21,false,false,true,true); expect(a==model.pose,"Nor while it waits")
	for p in [.1,.5,.9]:
		model.sync_cooling(p,7,true,true,true,true); var kept:Dictionary=model.pose.duplicate(); model.sync_cooling(p,7,false,true,true,true)
		expect(model.pose==kept and not model.parts.Spray.visible and not model.parts.Spouts.visible,"Stopped work keeps its place and its water off"); other.sync_cooling(p,7,false,true,true,true); expect(other.pose==kept,"A saved game reopens as it was")
	model.sync_cooling(.5,7,true,true,false,true); expect(not model.parts.Spray.visible,"No coolant, no spray")
	model.sync_cooling(0,0,false,false,true,true); expect(not model.ingots.visible,"A new station is empty")
	model.sync_cooling(.5,0,true,true,true,true); expect(is_equal_approx(model.pose.filled,6.),"Half a batch has brought six rows")
	model.sync_cooling(.5,5,true,true,true,false); expect(not model.ingots.visible and not model.parts.Spray.visible,"An unusable building shows none")
	model.sync_cooling(.5,1000001,true,true,true,true); expect(is_equal_approx(model.pose.turn,0.) and model.pose.filled==400.,"A very old station still counts right: %s"%model.pose)
