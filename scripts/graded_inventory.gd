extends RefCounted
## G1 retains legacy keys; higher grades use good@grade in stock/buffer/cart maps.
## Piles and settlers keep the good ID and grade as separate fields.
static func key(good: String, grade: int = 1) -> String:
	return good if grade <= 1 else good + "@" + str(grade)
static func good(token: String) -> String: return token.get_slice("@",0)
static func grade(token: String) -> int: return maxi(1,int(token.get_slice("@",1))) if "@" in token else 1
static func quantity(stock: Dictionary, id: String, minimum: int = 1, maximum: int = 0) -> float:
	var total := 0.0
	for token in stock:
		var level := grade(str(token))
		if good(str(token)) == id and level >= minimum and (maximum == 0 or level <= maximum): total += DataSchema.number(stock[token])
	return total
static func plan(stock: Dictionary, entries: Array, grades: Dictionary={}) -> Dictionary:
	var selected := {}
	for entry in entries:
		var left: float = entry.qty
		# Only this good's own few grades are looked at, lowest first, however much else is in store.
		var keys: Array=[]
		if grades.is_empty():
			for token in stock:
				if str(token).begins_with(entry.good) and good(str(token)) == entry.good: keys.append(token)
			if keys.size() > 1: keys.sort_custom(func(a,b): return grade(str(a)) < grade(str(b)))
		for token in grades.get(entry.good,keys):
			var level := grade(str(token))
			if good(str(token)) != entry.good or level < int(entry.get("min_grade",1)) or (int(entry.get("max_grade",0)) > 0 and level > int(entry.max_grade)): continue
			var amount := minf(left,maxf(0,DataSchema.number(stock[token])-DataSchema.number(selected.get(token))))
			if amount > 0: selected[token] = DataSchema.number(selected.get(token)) + amount; left -= amount
			if left <= 0.000001: break
		if left > 0.000001: return {"ok":false,"missing":str(entry.good)+" G"+str(entry.get("min_grade",1)),"items":{}}
	return {"ok":true,"items":selected}
static func take(stock: Dictionary, items: Dictionary) -> void:
	for token in items: stock[token] = maxf(0,DataSchema.number(stock.get(token))-DataSchema.number(items[token]))
static func add(stock: Dictionary, id: String, amount: float, level: int = 1) -> void:
	var token := key(id,level)
	stock[token] = DataSchema.number(stock.get(token)) + amount
static func equip(world,s) -> bool:
	var selected := plan(world.stock,[{"good":"tool","qty":1,"min_grade":1,"max_grade":3}])
	if not selected.ok: return false
	for token in selected.items:
		take(world.stock,selected.items)
		s.basic_tool = true; s.tool_grade = grade(token)
		return true
	return false
