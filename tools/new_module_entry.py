#!/usr/bin/env python3
"""Catalog entry and module page for a module the game does not have yet (tools/asset-promote --new).

Everything here follows docs/asset-workflow/promotion-rules.md. The entry is a placeable prototype: no
recipes, no workers, the normal 48-hour build. Cost, research gate and unlock data are generated and listed
under "provisional" so they are easy to find when the owner balances them; quantities are placeholders on
purpose (owner, 2026-09-18: quantities will be rebalanced, do not tune them here).
"""
import json
import asset_contract
import re
from pathlib import Path

CATALOG = "data/catalog/buildings.json"
GOODS = "data/catalog/goods.json"
MODULE_DOCS = "docs/modules"
PROVISIONAL = ["construction_cost", "research", "unlock"]

# What the model is made of -> good (promotion-rules.md section 2, table 1). Later entries by technology level.
MATERIAL_GOODS = {
    "Shared_Brick": "brick", "Shared_Refractory": "brick", "Shared_Concrete": "concrete", "Shared_Timber": "wood",
    "Shared_Copper": "copper_plates", "Shared_Glass": "glass", "Shared_Stainless": "durable_alloy",
    "Shared_BlueShell": "steel", "Shared_Roof": "steel",
}
ELECTRICAL = ("Accent_CabinetGrey", "Emissive_LedTeal", "Emissive_BeaconGreen", "Emissive_BeaconAmber", "Emissive_BeaconRed", "Accent_RobotOrange")
PIPED_CLASSES = ("gas", "liquid", "steam", "air", "exhaust")
# Capital components named in a spec's "components" list or found in its notes (section 2, table 2).
COMPONENT_GOODS = ("motor", "compressor", "vessel", "filter_media", "moving_parts", "piping", "frame", "wire", "electrical_components",
                   "high_temperature_alloy", "conductive_alloy", "flexible_alloy", "lightweight_alloy", "durable_alloy")
COUNTED = ("motor", "compressor", "vessel")
RESEARCH_BY_TL = {1: "basic_furnace", 2: "basic_furnace", 3: "steelmaking", 4: "steelmaking", 5: "weapons_repair"}
ROOM_GRADE_BY_TL = {1: 1, 2: 1, 3: 2, 4: 3, 5: 4}


def goods_index(project):
    rows = json.loads((Path(project) / GOODS).read_text())
    rows = rows if isinstance(rows, list) else rows.get("goods", [])
    return {row["id"]: row.get("name", row["id"]) for row in rows}


def catalog_rows(project):
    return {row["id"]: row for row in json.loads((Path(project) / CATALOG).read_text())}


def construction_cost(candidate, metrics, goods):
    """Goods chosen by the rules; quantities are flat placeholders (5 per bulk good, 10 for the main one, 1 per counted component)."""
    level = int(candidate.get("tech_level", 3))
    chosen = []

    def add(good):
        if good in goods and good not in chosen:
            chosen.append(good)
    used = set((metrics.get("style", {}) or {}).get("materials", {}).values())
    shares = ((metrics.get("coverage", {}) or {}).get("summary", {}) or {})
    for token in sorted(used):
        if token == "Shared_Iron":
            add("iron" if level <= 3 else "steel")
        elif token in MATERIAL_GOODS:
            add(MATERIAL_GOODS[token])
        elif token == "Accent_CableBlack":
            add("wire" if level <= 3 else "electrical_components")
        elif token in ELECTRICAL:
            add("wire" if level <= 3 else "electrical_components")   # before TL4 a cabinet is a switchboard: wire, not electronics
    if any(port.get("transport_class") in PIPED_CLASSES for port in candidate.get("ports", []) + [c for a in candidate.get("port_areas", []) for c in a["connections"]]):
        add("piping")
    if candidate.get("moving_groups"):
        add("moving_parts")
    add({1: "parts", 2: "parts", 3: "iron_parts"}.get(level, "steel_parts"))
    named = [str(item) for item in candidate.get("components", [])]
    text = (candidate.get("notes", "") + " " + candidate.get("ladder_note", "")).lower()
    for good in COMPONENT_GOODS:
        if good in named or re.search(r"\b" + re.escape(goods.get(good, good).lower()) + r"\b", text):
            add(good)
    if not chosen:
        add("iron" if level <= 3 else "steel")
    main = chosen[0]
    if shares:
        main = "steel" if "steel" in chosen and float(shares.get("paint", 0)) > 0.08 else main
    return {good: (1 if good in COUNTED else 10 if good == main else 5) for good in chosen}


def research_gate(candidate, rows, ladders):
    """The rung below's gate, else the ladder's first installed rung, else a gate by technology level."""
    ladder = (ladders or {}).get(candidate.get("ladder") or "", {})
    rungs = sorted(ladder.get("rungs", []), key=lambda rung: rung.get("grade", 0))
    below = [rung for rung in rungs if rung.get("grade", 0) < int(candidate.get("grade") or 0)]
    for rung in list(reversed(below)) + rungs:
        gate = rows.get(rung.get("building") or rung.get("id"), {}).get("research")
        if gate:
            return gate
    return RESEARCH_BY_TL[int(candidate.get("tech_level", 3))]


def unlock_block(candidate):
    level, grade, industry = int(candidate.get("tech_level", 3)), int(candidate.get("grade") or 1), candidate["industry"]
    block = {"room": industry + "_room", "room_grade": ROOM_GRADE_BY_TL[level], "knowledge": {industry: 10 * grade * level},
             "practice": {"industry": industry}}
    if candidate.get("ladder"):
        block["practice"]["prefer_ladder"] = candidate["ladder"]
    return block


def model_height(metrics, candidate):
    """Top of the near model in metres, from the build metrics; the spec's limit when the metrics do not say."""
    bounds = (metrics.get("near") or {}).get("bounds")
    try:
        if isinstance(bounds, dict):
            return float((bounds.get("max") or bounds.get("maximum"))[1])
        return float(max(point[1] for point in bounds))
    except (TypeError, ValueError, IndexError, KeyError):
        return float(candidate.get("height_max", 4.0))


def display_name(candidate, ladders):
    ladder = (ladders or {}).get(candidate.get("ladder") or "", {})
    for rung in ladder.get("rungs", []):
        if (rung.get("building") or rung.get("id")) == candidate["id"] and rung.get("type_name"):
            return "%s G%d · %s" % (ladder.get("name", candidate["ladder"].title()), int(rung["grade"]), rung["type_name"])
    return candidate.get("name") or candidate["id"].replace("_", " ").title()


def generate(project, candidate, family, metrics, ladders=None):
    project = Path(project)
    goods, rows = goods_index(project), catalog_rows(project)
    if isinstance(ladders, dict) and "ladders" in ladders:
        ladders = ladders["ladders"]
    if isinstance(ladders, list):
        ladders = {row["id"]: row for row in ladders}
    height = model_height(metrics, candidate)
    entry = {"id": candidate["id"]}
    for field in ("ladder", "grade", "tech_level", "industry"):
        if candidate.get(field) is not None:
            entry[field] = candidate[field]
    cost = construction_cost(candidate, metrics, goods)
    entry.update({
        "name": display_name(candidate, ladders),
        "footprint": candidate["footprint"],
        "asset": "res://" + family["install_dir"] + "/" + candidate["id"] + ".glb",
        "factory": family["factory"], "prototype": True, "hit_height": round(min(max(height, 1.0), float(candidate.get("height_max", height))) + 0.1, 1),
        "color": "7f8b8d", "module": candidate.get("kind", "module") == "module", "worker_slots": 0, "allowed_recipes": [],
        "construction_cost": cost, "construction_hours": 48,
        "research": research_gate(candidate, rows, ladders), "unlock": unlock_block(candidate), "provisional": list(PROVISIONAL),
        "description": "%s. Placeable prototype: processing is not configured yet. Provisional cost: %s." % (
            (candidate.get("ladder_note") or candidate.get("name") or candidate["id"]).rstrip("."),
            ", ".join("%d %s" % (amount, goods.get(good, good)) for good, amount in cost.items())),
        "ports": candidate.get("ports", []),
    })
    for field in ("port_areas", "kind", "mount", "sockets", "slot_form", "motion", "moving_groups", "animation", "spray_groups"):
        if field in candidate: entry[field] = candidate[field]
    if candidate.get("metrics"): entry["metrics"]=candidate["metrics"]
    entry["placeable"] = candidate.get("kind", "module") not in ("attachment", "slot_section")
    if not entry["placeable"]: entry["description"]=entry["description"].replace("Placeable prototype", "Host-mounted prototype")
    return entry


def entry_text(entry):
    """Formatted like the hand-written catalog: two-space indent inside the array, one port per line."""
    body = dict(entry); ports = body.pop("ports", [])
    lines = json.dumps(body, indent=2, ensure_ascii=False).split("\n")
    if ports:
        lines[-2] += ","
        lines[-1:] = ['  "ports": ['] + ["    " + json.dumps(port, ensure_ascii=False) + ("," if i < len(ports) - 1 else "") for i, port in enumerate(ports)] + ["  ]", "}"]
    return "\n".join("  " + line for line in lines)


def insert(catalog_text, text):
    end = catalog_text.rstrip().rfind("]")
    head = catalog_text[:end].rstrip()
    if not head.endswith("}"):
        raise ValueError("Unexpected end of " + CATALOG)
    result = head + ",\n" + text + "\n]\n"
    json.loads(result)
    return result


def module_doc(entry, candidate, metrics, goods):
    lods = {name: (metrics.get(name) or {}).get("triangles", "-") for name in ("near", "medium", "far")}
    cost = ", ".join("%d %s" % (amount, goods.get(good, good)) for good, amount in entry["construction_cost"].items())
    lines = ["# " + entry["name"], "",
             "Generated by `tools/asset-promote --new` from `tools/candidates` and the build metrics. Cost, research gate and unlock data are",
             "**provisional** (`docs/asset-workflow/promotion-rules.md`); %s with no recipe." % ("a placeable prototype" if entry.get("placeable",True) else "a host-mounted prototype"), "",
             "| | |", "|---|---|",
             "| Kind | `%s` |" % entry["id"],
             "| Ladder, grade | %s, G%s |" % (entry.get("ladder") or "none", entry.get("grade") or "-"),
             "| Technology level | TL%s |" % entry.get("tech_level", "-"),
             "| Industry | %s |" % entry.get("industry", "-"),
             "| Footprint | %d×%d tiles |" % tuple(entry["footprint"]),
             "| Model | `%s` (factory `%s`) |" % (entry["asset"].replace("res://", ""), entry["factory"]),
             "| Triangles near / medium / far | %s |" % (" / ".join(str(lods.get(k, "-")) for k in ("near", "medium", "far")) if isinstance(lods, dict) else "-"),
             "| Provisional cost | %s |" % cost,
             "| Research gate today | `%s` |" % entry["research"],
             "| Unlock (room and practice) | %s, room grade %d; practice in %s |" % (entry["unlock"]["room"], entry["unlock"]["room_grade"], entry["unlock"]["practice"]["industry"]),
             "", "## Ports", "", "| Port | Edge tile | Direction | Kind | Class | Height |", "|---|---|---|---|---|---|"]
    for port in entry.get("ports", []):
        lines.append("| `%s` | %s | %s | %s | %s | %s m |" % (port["id"], port["offset"], port["direction"], port["kind"], port["transport_class"], port["height"]))
    if entry.get("port_areas"):
        lines += ["", "## Connector areas", ""]
        for area in entry["port_areas"]:
            lines.append("- `%s`: %s %s bank on %s tile %s; connections: %s" %
                         (area["id"],area["kind"],area["area"],area["direction"],area["offset"],", ".join(c["id"] for c in area["connections"])))
    for field in ("kind", "mount", "sockets", "slot_form", "motion", "moving_groups", "animation", "spray_groups"):
        if field in entry: lines += ["", "**%s:** `%s`" % (field,json.dumps(entry[field]))]
    note = (candidate.get("notes") or "").strip()
    if note:
        lines += ["", "## Design note", "", note]
    return "\n".join(lines) + "\n"
