extends RefCounted
static func build(view,root,broken: bool) -> void:
	var paint:=Color("875f47") if broken else Color("5b7d88")
	view.box(root,Vector3(1.95,0.35,4.4),Vector3(0,0.65,0),paint)
	view.box(root,Vector3(1.8,1.15,1.45),Vector3(0,1.3,-0.45),paint)
	view.box(root,Vector3(1.85,0.55,1.2),Vector3(0,0.95,-1.7),paint.darkened(0.1))
	view.box(root,Vector3(1.55,0.65,0.07),Vector3(0,1.55,-1.2),Color("465552") if broken else Color("9ec8c9"))
	for x in [-0.93,0.93]:
		view.box(root,Vector3(0.08,0.65,1.05),Vector3(x,1.55,-0.4),Color("485651") if broken else Color("8cb6bb"))
		view.box(root,Vector3(0.13,0.55,1.7),Vector3(x,1,1.1),paint)
	view.box(root,Vector3(1.8,0.5,0.12),Vector3(0,1,1.95),paint)
	for z in [-2.25,2.25]: view.box(root,Vector3(2,0.16,0.16),Vector3(0,0.65,z),Color("9ca29c"))
	for x in [-0.65,0.65]: view.box(root,Vector3(0.3,0.2,0.06),Vector3(x,1,-2.31),Color("c8b88d"))
	for x in [-1,1]:
		for z in [-1.5,1.5]:
			var wheel=view.cylinder(root,0.44,0.25,Vector3(x,0.43,z),Color("282d2b"))
			wheel.rotation.z=PI/2
	if broken:
		var hood=view.box(root,Vector3(1.8,0.1,1.2),Vector3(0,1.6,-1.55),paint.darkened(0.1))
		hood.rotation.x=-0.6
