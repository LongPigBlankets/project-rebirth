extends RefCounted
## Surveys accumulate operating time in the simulation. Geological knowledge belongs to the site.
const ID := "survey_and_assay_g1"
const STATIONS := ["survey_and_assay_g1", "survey_and_assay_g2", "survey_and_assay_g3"]
const DAYS := [120, 90, 60, 45]
const Frontier = preload("res://scripts/frontier.gd")
const Routes = preload("res://scripts/module_routes.gd")
const Iron = preload("res://scripts/iron_pit.gd")

static func is_control(kind: String) -> bool:
	return kind.begins_with("mine_control_g")

static func can_survey(kind: String) -> bool:
	return is_control(kind) or kind in STATIONS

static func grade(kind: String) -> int:
	return STATIONS.find(kind) + 1

static func radius_m(kind: String = ID) -> float:
	return float(Routes.row(kind if kind in STATIONS else ID).survey_radius_m)

static func within_radius(offset: Vector2, radius: float) -> bool:
	return offset.length_squared() <= radius * radius

static func point(b) -> Vector2:
	var pos: Vector3 = b.world_position()
	return Vector2(pos.x, pos.z)

static func can_dispatch(control, station) -> bool:
	return control != null and station != null and is_control(control.kind) and station.kind in STATIONS and within_radius(point(station) - point(control), Iron.CONTROL_RANGE)

static func upgrade_saved_stations(world) -> void:
	for b in world.buildings:
		if b.stats.get("survey_layout") != 1: continue
		var old_centre := point(b)
		var key := "%d,%d/%d" % [old_centre.x, old_centre.y, grade(b.kind)]
		if world.frontier.survey_reports.has(key):
			world.frontier.survey_reports[key].station_id = b.id
		# Use the normal placement checks against the fully restored map. A
		# crowded old station can adopt the full building on relocation.
		if world.placement_error(b.kind, b.tile, b.quarter_turns, b.id, true).is_empty():
			b.stats.survey_layout = 2

static func start(world, issuer, host) -> bool:
	if issuer == null or host == null or not can_survey(host.kind): return false
	if issuer.id != host.id and not can_dispatch(issuer, host): return false
	if not world.usable_building(issuer) or not world.usable_building(host) or issuer.mode != "production" or host.mode != "production": return false
	if host.stats.has("survey_seconds"): return false
	host.stats.survey_seconds = 0.0
	return true

static func seam_details(qualities: Array, level: int) -> Dictionary:
	var details := {}
	if level == 1:
		details.seam_band = "more than 2" if qualities.size() > 2 else str(qualities.size())
	elif level >= 2:
		details.seam_count = qualities.size()
		details.above_60 = qualities.any(func(q): return q > 60)
		details.below_60 = qualities.any(func(q): return q < 60)
		if level == 3: details.qualities = qualities.duplicate()
	return details

static func sample(world, host) -> Array:
	var origin := point(host)
	var radius := radius_m(host.kind)
	var findings := []
	for deposit in world.resources:
		if deposit.good not in ["coal", "clay"] or deposit.quantity <= 0 or deposit.exhausted: continue
		var pos := Definitions.tile_center(deposit.cell)
		var offset := Vector2(pos.x, pos.z) - origin
		if within_radius(offset, radius):
			findings.append({"good": deposit.good, "cell": [deposit.cell.x, deposit.cell.y], "distance_m": offset.length()})
	# Geological surveying detects the buried deposit before anyone strips the overburden.
	var nearest := origin.clamp(Frontier.PATCH.position, Frontier.PATCH.end)
	if within_radius(nearest - origin, radius):
		var cell := Vector2i(nearest / Definitions.TILE_SIZE).clamp(Frontier.PATCH_TILES.position, Frontier.PATCH_TILES.end - Vector2i.ONE)
		var iron := seam_details(Iron.QUALITY, grade(host.kind))
		iron.merge({"good": "hematite", "cell": [cell.x, cell.y], "distance_m": origin.distance_to(nearest)})
		findings.append(iron)
	return findings

static func tick(world, host) -> void:
	# Discard instantaneous readings from pre-survey saves.
	host.stats.erase("survey_findings")
	if not host.stats.has("survey_seconds"): return
	if not world.usable_building(host) or host.mode != "production": return
	var level := grade(host.kind)
	host.stats.survey_seconds += Definitions.TICK
	if host.stats.survey_seconds < DAYS[level] * Definitions.DAY_SECONDS: return
	host.stats.erase("survey_seconds")
	var findings := sample(world, host)
	var centre := point(host)
	var key := "%d,%d/%d" % [centre.x, centre.y, level]
	world.frontier.survey_reports[key] = {"centre": [centre.x, centre.y], "grade": level, "findings": findings, "station_id": host.id}
	for hit in findings:
		if hit.good == "hematite":
			world.frontier.iron_survey_grade = maxi(world.frontier.iron_survey_grade, level)

static func report_text(report: Dictionary) -> String:
	var lines := PackedStringArray()
	for hit in report.findings:
		var line := "%s · tile %d, %d · %.1f m" % [str(hit.good).capitalize(), hit.cell[0], hit.cell[1], hit.distance_m]
		if hit.has("seam_band"):
			line += " · 1 seam" if hit.seam_band == "1" else " · %s seams" % hit.seam_band
		if hit.has("seam_count"):
			line += " · %d seams" % hit.seam_count
			line += "\nAbove 60%%: %s · Below 60%%: %s" % ["yes" if hit.above_60 else "no", "yes" if hit.below_60 else "no"]
		if hit.has("qualities"):
			var values := PackedStringArray()
			for i in hit.qualities.size(): values.append("S%d %d%%" % [i + 1, hit.qualities[i]])
			line += "\n" + ", ".join(values)
		lines.append(line)
	return "\n".join(lines) if not lines.is_empty() else "No mineral deposits found in this area."

static func live_text(world, b) -> String:
	var lines := PackedStringArray()
	var hosts := [b]
	if is_control(b.kind):
		for other in world.buildings:
			if can_dispatch(b, other): hosts.append(other)
	for host in hosts:
		if host.stats.has("survey_seconds"):
			var remaining: float = DAYS[grade(host.kind)] - float(host.stats.survey_seconds) / Definitions.DAY_SECONDS
			var state := "Surveying" if world.usable_building(host) and host.mode == "production" else "Survey paused"
			lines.append("%s · %s · %.1f days left" % [host.display_name, state, ceilf(remaining * 10) / 10])
	for report in world.frontier.survey_reports.values():
		var centre := Vector2(report.centre[0], report.centre[1])
		var reach := Iron.CONTROL_RANGE if is_control(b.kind) else 0.0
		if report.get("station_id", -1) == b.id or within_radius(centre - point(b), reach):
			var label := "Area geology" if int(report.grade) == 0 else "G%d survey" % report.grade
			lines.append("%s · %.0f, %.0f m\n%s" % [label, centre.x, centre.y, report_text(report)])
	return "\n".join(lines)
