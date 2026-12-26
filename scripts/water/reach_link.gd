extends RefCounted
## Shared faces of two active pages, evaluated once, west to east or north
## to south. A transfer is an accounted outlet/inlet for the two local budgets.
const Reach=preload("res://scripts/water/river_reach.gd")
const N:=Reach.N
var left:Reach.Solver
var right:Reach.Solver
var east:bool
var fall:=PackedFloat64Array()
var flux:=PackedFloat64Array()

func _init(a:Reach,b:Reach,x_axis:bool) -> void:
	left=a.sim
	right=b.sim
	east=x_axis
	flux.resize(N)
	for k in N:
		fall.append(a.grade((k+1)*N-1 if east else N*(N-1)+k,b,k*N if east else k,east))

func prepare() -> void:
	for k in N:
		var i:=(k+1)*N-1 if east else N*(N-1)+k
		var j:=k*N if east else k
		var previous:=left.face_x[i] if east else left.face_z[i]
		var q:=left.rate_between(left.surface(i),right.surface(j),maxf(left.bed[i],right.bed[j]),-INF,previous,-1.,fall[k])
		flux[k]=q
		if q>0.: left._demand[i]+=q*left.dt
		else: right._demand[j]-=q*left.dt

func commit() -> void:
	for k in N:
		var i:=(k+1)*N-1 if east else N*(N-1)+k
		var j:=k*N if east else k
		var q:=flux[k]*(left._scale[i] if flux[k]>0. else right._scale[j])
		if east:
			left.face_x[i]=q
			left.flow_x[i]+=.5*q
			right.flow_x[j]+=.5*q
		else:
			left.face_z[i]=q
			left.flow_z[i]+=.5*q
			right.flow_z[j]+=.5*q
		if q>0.: _transport(left,i,right,j,q*left.dt)
		elif q<0.: _transport(right,j,left,i,-q*left.dt)

func _transport(a:Reach.Solver,i:int,b:Reach.Solver,j:int,amount:float) -> void:
	var silt:float=a.quality.concentration[i]*amount
	var waste:float=a.quality.pollutant_concentration[i]*amount
	a.depth[i]-=amount/4.
	b.depth[j]+=amount/4.
	a.drained_volume+=amount
	b.source_volume+=amount
	a.quality.suspended[i]-=silt
	a.quality.discharged_mass+=silt
	b.quality.suspended[j]+=silt
	b.quality.added_mass+=silt
	a.quality.pollutant[i]-=waste
	a.quality.pollution_discharged+=waste
	b.quality.pollute(j,waste)
