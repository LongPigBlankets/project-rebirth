extends RefCounted
## The valley's weather, worked out from the game clock (hours since the game began) and the
## game's seed alone, so every system sees the same sky and a loaded game keeps its weather.
## - Cloud follows a five-day cycle from the game's day 1 (the owner's): two sunny days, a
##   day of scattered cloud, a cloudy day, then a day of full cloud. Each day's cloud turns
##   into the next day's over the night, while the sky is dark.
## - Rain falls once a week, on a day and at hours the seed picks (the owner's "random rain,
##   every 7th day"). Cloud builds over the valley ahead of a spell and clears after it, and
##   the ground stays wet for some hours. The first two days stay dry.

## The share of the sky covered on each day of the cycle.
const CYCLE:=[0.0,0.0,0.3,0.7,1.0]
## Hours from a day's start over which its cloud turns into the next day's.
const TURN:=Vector2(22.0,26.0)
const WEEK:=7
## Hours over which cloud builds before a rain spell and clears after it.
const FRONT_HOURS:=3.0
## Hours over which rain sets in or eases off.
const RAIN_EASE:=0.5
## Hours rain takes to soak the ground, and the ground takes to dry after it.
const SOAK_HOURS:=1.0
const DRY_HOURS:=6.0

## The share of the sky the clouds cover: the cycle's, or a rain front's where heavier.
static func cover(hours:float,seed:int,cycle:Array=CYCLE) -> float:
	return maxf(cycle_cover(hours,cycle),front(hours,seed))

## The cycle's cloud at a time: the day's, turning into the next day's over the night.
static func cycle_cover(hours:float,cycle:Array=CYCLE) -> float:
	if cycle.is_empty(): return 0.0
	var day:=floori(hours/24.0)
	var into:=hours-float(day)*24.0
	var today:=float(cycle[posmod(day,cycle.size())])
	if into>=TURN.x:
		return lerpf(today,float(cycle[posmod(day+1,cycle.size())]),smoothstep(TURN.x,TURN.y,into))
	if into<TURN.y-24.0:
		return lerpf(float(cycle[posmod(day-1,cycle.size())]),today,smoothstep(TURN.x-24.0,TURN.y-24.0,into))
	return today

## A day's rain spell: x the hour it starts, y how many hours it lasts, z how heavy it is
## (0 to 1). A dry day has none (zero length).
static func spell(day:int,seed:int) -> Vector3:
	if day<0: return Vector3.ZERO
	var week:=floori(float(day)/WEEK)
	var pick:=_mix(week*7919+seed)
	# Week one's rain keeps off the first two days.
	var rain_day:=week*WEEK+(2+pick%(WEEK-2) if week==0 else pick%WEEK)
	if day!=rain_day: return Vector3.ZERO
	var r:=_mix(pick+101)
	# Starting between 07:00 and 15:00 and lasting three to seven hours, so it falls by day.
	return Vector3(7.0+float(r%9),3.0+float((r/9)%5),0.6+0.1*float((r/45)%5))

## How hard it rains (0 to 1).
static func rain(hours:float,seed:int) -> float:
	var day:=floori(hours/24.0)
	var s:=spell(day,seed)
	if s.y<=0.0: return 0.0
	var into:=hours-float(day)*24.0
	return s.z*smoothstep(s.x,s.x+RAIN_EASE,into)*(1.0-smoothstep(s.x+s.y-RAIN_EASE,s.x+s.y,into))

## The cloud a rain front brings: full over the spell, building before it and clearing
## after (yesterday's spell may still be clearing after midnight).
static func front(hours:float,seed:int) -> float:
	var day:=floori(hours/24.0)
	var most:=0.0
	for back in [0,1]:
		var s:=spell(day-back,seed)
		if s.y<=0.0: continue
		var into:=hours-float(day-back)*24.0
		most=maxf(most,smoothstep(s.x-FRONT_HOURS,s.x-RAIN_EASE,into)*(1.0-smoothstep(s.x+s.y+RAIN_EASE,s.x+s.y+FRONT_HOURS,into)))
	return most

## How wet the ground is (0 to 1): soaking while it rains, drying after.
static func wetness(hours:float,seed:int) -> float:
	var day:=floori(hours/24.0)
	var most:=0.0
	for back in [0,1]:
		var s:=spell(day-back,seed)
		if s.y<=0.0: continue
		var into:=hours-float(day-back)*24.0
		if into<s.x: continue
		var soaked:=minf(minf(into,s.x+s.y)-s.x,SOAK_HOURS)/SOAK_HOURS
		var drying:=1.0-smoothstep(s.x+s.y,s.x+s.y+DRY_HOURS,into)
		most=maxf(most,soaked*drying)
	return most

## A well-mixed integer from an integer (deterministic on every machine): kept to 32 bits,
## so the products never overflow.
static func _mix(n:int) -> int:
	n=n&0xffffffff
	n=(((n>>16)^n)*0x45d9f3b)&0xffffffff
	n=(((n>>16)^n)*0x45d9f3b)&0xffffffff
	return ((n>>16)^n)&0x7fffffff
