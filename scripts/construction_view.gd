extends RefCounted
## Reuses shared materials; no construction lights or per-frame mesh generation.
static func build(view,root,width: float,depth: float) -> void:
	view.box(root,Vector3(width,0.12,depth),Vector3(0,0.08,0),Color("786d53"))
	for x in [-width*0.45,width*0.45]:
		for z in [-depth*0.45,depth*0.45]: view.box(root,Vector3(0.15,2,0.15),Vector3(x,1,z),Color("bc955a"))
	for z in [-depth*0.45,depth*0.45]: view.box(root,Vector3(width,0.13,0.13),Vector3(0,1.5,z),Color("aa854f"))
	for x in [-width*0.45,width*0.45]: view.box(root,Vector3(0.13,0.13,depth),Vector3(x,1.5,0),Color("aa854f"))
	for i in range(3): view.box(root,Vector3(minf(1,width*0.3),0.22,0.4),Vector3((i-1)*0.35,0.3+i*0.2,0),Color("9b7053"))
