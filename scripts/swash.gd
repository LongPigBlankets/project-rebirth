extends RefCounted
## Godot port of Zicore's Swash longwaves.ts. See docs/licenses/Swash.txt.
## Rotate the shore normal to +Z. One long groundswell crosses a shorter
## JONSWAP sea. Each of the eleven younger components carries equal energy.
const COUNT:=12
const SHELF:=12.0
const PERIOD:=7.7
const REGULAR:=0.9
const LIMIT:=PI/4.0
# Independent of the fast swell clock. A lunar day has two high waters.
const TIDE_PERIOD:=44700.0
const TIDE_AMPLITUDE:=1.05
var components:=PackedVector4Array()
var packed:=PackedVector4Array()

static func tide_height(game_seconds:float) -> float:
	return TIDE_AMPLITUDE*sin(TAU*fposmod(game_seconds,TIDE_PERIOD)/TIDE_PERIOD)

static func _wavenumber(omega:float) -> float:
	var k:=omega*omega/9.81
	for i in 6:
		var th:=tanh(k*SHELF)
		k-=(9.81*k*th-omega*omega)/(9.81*(th+k*SHELF*(1.0-th*th)))
	return k

static func _quantile(cdf:PackedFloat64Array,u:float) -> float:
	var target:=cdf[-1]*u
	var i:=clampi(cdf.bsearch(target),1,cdf.size()-1)
	return (i-1+inverse_lerp(cdf[i-1],cdf[i],target))/(cdf.size()-1)

static func _spectrum() -> PackedFloat64Array:
	var cdf:=PackedFloat64Array([0.0])
	for i in 400:
		var f:=0.85+(i+0.5)*0.001
		var sigma:=0.07 if f<=1.0 else 0.09
		var peak:=exp(-0.5*pow((f-1.0)/sigma,2.0))
		cdf.append(cdf[-1]+pow(f,-5.0)*exp(-1.25*pow(f,-4.0))*pow(7.0,peak))
	return cdf

static func _spread(f:float,u:float) -> float:
	var s:=25.0*pow(f,5.0 if f<=1.0 else -2.5)
	var cdf:=PackedFloat64Array([0.0])
	for i in 720:
		cdf.append(cdf[-1]+pow(cos(PI*((i+0.5)/720.0-0.5)),2.0*s))
	return TAU*(_quantile(cdf,u)-0.5)

func _init() -> void:
	var young:=COUNT-1
	var frequencies:=PackedFloat64Array([1.0])
	var offsets:=PackedFloat64Array()
	var spectrum:=_spectrum()
	var mean:=-0.16+REGULAR*LIMIT
	var core:=-0.16-(1.0-REGULAR)*LIMIT
	var narrow:=1.0
	for j in young:
		var f:=0.85+0.40*_quantile(spectrum,(j+0.5)/young)
		var angle:=_spread(f,((j*7)%young+0.5)/young)
		if absf(angle)>0.000001:
			narrow=minf(narrow,((LIMIT if angle>0.0 else -LIMIT)-mean)/angle)
		offsets.append(angle)
		frequencies.append(f*1.15)
	for i in COUNT:
		var dir:=core if i==0 else mean+narrow*offsets[i-1]
		var omega:=TAU*frequencies[i]/PERIOD
		var k:=_wavenumber(omega)
		var share:=REGULAR if i==0 else (1.0-REGULAR)/young
		components.append(Vector4(k*sin(dir),k*cos(dir),omega,0.27*sqrt(2.0*share)))
	packed.resize(COUNT)

func sample(seconds:float) -> PackedVector4Array:
	# Wrap the phase in double precision to avoid jitter on long saves.
	for i in COUNT:
		var c:=components[i]
		c.z=wrapf(TAU*(i*0.5698402909+0.17)-c.z*seconds,-PI,PI)
		packed[i]=c
	return packed
