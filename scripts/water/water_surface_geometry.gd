extends RefCounted
## Presentation reconstruction only. Cell centres, gameplay depths and budgets
## stay authoritative. Natural banks interpolate over at most one half-cell.
static func node(sim,x: int,z: int,hard: Dictionary) -> Vector3:
	var sum:=0.0; var count:=0; var fixed:=0.0; var fixed_count:=0
	for dz in [-1,0]:
		for dx in [-1,0]:
			if not sim.valid_cell(x+dx,z+dz): continue
			var i:int=sim.index(x+dx,z+dz)
			sum+=sim.bed[i]; count+=1
			if hard.has(i): fixed+=sim.bed[i]; fixed_count+=1
	var p:=Vector3(x*sim.cell_size,sum/maxi(count,1),z*sim.cell_size)
	if fixed_count>0: p.y=fixed/fixed_count
	elif x>0 and z>0 and x<sim.width and z<sim.height:
		p.x+=sin(x*2.71+z*1.31)*sim.cell_size*.14
		p.z+=sin(z*2.13-x*1.79)*sim.cell_size*.14
	return p

static func level(sim,x: int,z: int) -> float:
	var total:=0.0; var count:=0
	for dz in [-1,0]:
		for dx in [-1,0]:
			if not sim.valid_cell(x+dx,z+dz): continue
			var i:int=sim.index(x+dx,z+dz)
			if sim.depth[i]>.025: total+=sim.surface(i); count+=1
	return total/count if count>0 else -10000.0

static func clip(points: Array,heights: Array) -> Array:
	# Clip each bed triangle against its locally reconstructed water surface.
	var result:Array=[]
	for k in points.size():
		var n: int=(k+1)%points.size()
		var a:Vector3=points[k]; var b:Vector3=points[n]
		var da:float=heights[k]-a.y; var db:float=heights[n]-b.y
		if da>.015: result.append([Vector3(a.x,heights[k]+.012,a.z),da])
		if (da>.015)!=(db>.015):
			var t:float=(da-.015)/(da-db)
			var p:Vector3=a.lerp(b,t); p.y=lerpf(heights[k],heights[n],t)+.012
			result.append([p,.015])
	return result
