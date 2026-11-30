extends RefCounted
## Visual contract only: placement, room inventory and research remain separate.
static func set_open(host:Node3D,spec:Dictionary,id:String,open:bool)->bool:
	for socket in spec.get("sockets",[]):
		if str(socket.id)!=id:continue
		var cover:=host.find_child(str(socket.cover_group),true,false) as Node3D
		if cover==null:return false
		cover.visible=not open
		return true
	return false

## Supported docking sleeve. Host setbacks differ; the room mount stays unchanged.
## Owned by the host socket and removed together when the attachment is detached.
static func add_collar(host:Node3D,spec:Dictionary,id:String)->Node3D:
	for socket in spec.get("sockets",[]):
		if str(socket.id)!=id:continue
		var anchor:=host.find_child("Socket_"+id,true,false) as Node3D
		if anchor==null:return null
		var prior:=anchor.get_node_or_null("DoorCollar") as Node3D
		if prior!=null:return prior
		var depth:float=socket.get("host_wall_distance",0.0)
		if depth<=0:return null
		var collar:=Node3D.new();collar.name="DoorCollar";anchor.add_child(collar)
		var iron:=StandardMaterial3D.new();iron.resource_name="Workshop_DockIron"
		iron.albedo_color=Color(.035,.042,.045);iron.metallic=.7;iron.roughness=.72
		var width:float=socket.opening_width;var height:float=socket.opening_height
		for side in [-1,1]:_collar_box(collar,Vector3(side*(width/2+.03),height/2,-depth/2),Vector3(.06,height,depth),iron)
		_collar_box(collar,Vector3(0,height+.02,-depth/2),Vector3(width+.12,.04,depth),iron)
		return collar
	return null
static func _collar_box(parent:Node3D,position:Vector3,size:Vector3,material:Material)->void:
	var node:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=size;node.mesh=box
	node.material_override=material;node.position=position;parent.add_child(node)
