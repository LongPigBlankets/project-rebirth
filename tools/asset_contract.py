"""Portable asset contracts. No Blender/Godot imports; Godot mirrors the geometry in asset_contract.gd.

Coordinates are Godot metres. Area connections keep their bank identity and occupy row-major slots;
optional explicit `slot` indices keep an existing stub fixed when a connection is added/removed.
An area endpoint is routed independently, never an implicit adjacency connection to a whole neighbour.
"""
import copy
import math
import re

DIRECTIONS = {'north': (0, -1), 'east': (1, 0), 'south': (0, 1), 'west': (-1, 0)}
ASSET_KINDS = ('module', 'building', 'attachment', 'slot_section')
STATES = ('idle', 'active', 'blocked', 'disabled', 'construction')
ID = re.compile(r'^[A-Za-z][A-Za-z0-9_]*$')


def vector(value, size=3):
    return isinstance(value, (list, tuple)) and len(value) == size and all(
        isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) for v in value)


def endpoint_id(area, connection):
    return area + '__' + connection


def position(port, footprint):
    w, h = footprint
    i, j = port['offset']
    dx, dz = DIRECTIONS[port['direction']]
    lateral = port.get('lateral_m', 0.0)
    return [(i + .5) * 2 - w + dx - dz * lateral,
            float(port['height']), (j + .5) * 2 - h + dz + dx * lateral]


def ports(spec, tokens):
    """Expanded geometric endpoints, retaining area/connection IDs and row/column metadata.

    The authoritative spec/catalog remains unflattened. Only consumers expand this derived view.
    Ordinary ports keep their historical ids and heights.
    """
    result = copy.deepcopy(spec.get('ports', []))
    for area in spec.get('port_areas', []):
        shape = tokens['port_areas'][area['area']]
        columns = shape['grid'][0]
        for index, connection in enumerate(area['connections']):
            slot = connection.get('slot', index)
            row, column = divmod(slot, columns)
            result.append(dict(connection, id=endpoint_id(area['id'], connection['id']),
                               connection_id=connection['id'], area_id=area['id'], area_type=area['area'],
                               connection_mode='routed', offset=list(area['offset']), direction=area['direction'],
                               kind=area['kind'], row=row, column=column,
                               lateral_m=(column - (columns - 1) / 2) * shape['column_pitch_m'],
                               height=shape['rows_m'][row]))
    return result


def fitting(port, tokens):
    """Area pipes use ONE standard-size stub (not a class's legacy twin-liquid fitting)."""
    result = dict(tokens['ports'][port['transport_class']])
    if port.get('area_type'):
        shape = tokens['port_areas'][port['area_type']]
        if port['area_type'] == 'pipe':
            result.update(fitting='flange', radius_m=shape['stub_radius_m'])
        elif port['area_type'] == 'conveyor':
            result.update(fitting='roller_end', width_m=shape['width_m'])
        else:
            result.update(fitting='chute_mouth', aperture_m=shape['aperture_m'])
    return result


def port_problems(spec, tokens):
    problems, names, occupied, edges = [], set(), set(), {}
    footprint = spec.get('footprint')
    if not vector(footprint, 2) or any(v <= 0 or int(v) != v for v in footprint):
        return ['footprint needs two positive tile counts']
    def edge(p, label):
        direction, offset = p.get('direction'), p.get('offset')
        if direction not in DIRECTIONS or not vector(offset, 2) or any(int(v) != v for v in offset):
            problems.append(label + ': invalid edge/offset'); return
        x, z = offset; w, h = footprint
        on = {'north': z == 0, 'south': z == h-1, 'east': x == w-1, 'west': x == 0}[direction]
        if not (0 <= x < w and 0 <= z < h and on): problems.append(label + ': not on the declared edge tile')
        edges.setdefault(direction, set()).add(p.get('kind'))
    def name(value, label):
        if not isinstance(value, str) or not ID.fullmatch(value): problems.append(label + ': invalid id'); return
        if value in names: problems.append(label + ': duplicate endpoint/area id ' + value)
        names.add(value)
    for p in spec.get('ports', []):
        name(p.get('id'), 'port'); edge(p, 'port ' + str(p.get('id')))
        # Area geometry cannot be smuggled into an ordinary port to bypass class tiers.
        if any(k in p for k in ('area_id', 'area_type', 'lateral_m', 'connection_mode')):
            problems.append('ordinary ports cannot carry derived area fields')
        occupied.add((p.get('direction'), tuple(p.get('offset', []))))
    for area in spec.get('port_areas', []):
        aid = area.get('id'); name(aid, 'area'); edge(area, 'area ' + str(aid))
        shape = tokens.get('port_areas', {}).get(area.get('area'))
        if not shape: problems.append('area %s: unknown area type' % aid); continue
        if area.get('kind') not in ('in', 'out'): problems.append('area %s: kind must be in or out' % aid)
        key = (area.get('direction'), tuple(area.get('offset', [])))
        if key in occupied: problems.append('area %s: edge tile already occupied by a port or area' % aid)
        occupied.add(key)
        connections = area.get('connections', [])
        if not connections or len(connections) > shape['capacity']: problems.append('area %s: invalid connection count' % aid)
        slots, ids = set(), set()
        for index, c in enumerate(connections):
            cid = c.get('id')
            if not isinstance(cid, str) or not ID.fullmatch(cid) or cid in ids:
                problems.append('area %s: invalid/duplicate connection id' % aid)
            else: name(endpoint_id(str(aid), cid), 'connection')
            ids.add(cid)
            slot = c.get('slot', index)
            if not isinstance(slot, int) or isinstance(slot, bool) or not 0 <= slot < shape['capacity'] or slot in slots:
                problems.append('area %s: invalid/duplicate slot %s' % (aid, slot))
            slots.add(slot)
            cls = c.get('transport_class')
            if cls not in shape['classes'] or cls in tokens.get('adjacency_classes', []):
                problems.append('area %s: class %s cannot be banked here' % (aid, cls))
            if any(k in c for k in ('height', 'offset', 'direction', 'kind', 'lateral_m')):
                problems.append('area %s: connection geometry/polarity comes from its bank' % aid)
    # Preserve legacy single-port layouts; the no-mixed-edges rule governs new area contracts.
    if spec.get('port_areas'):
        if any('in' in kinds and 'out' in kinds for kinds in edges.values()):
            problems.append('input and output connections share an edge')
        opposite = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
        ins = [d for d, kinds in edges.items() if 'in' in kinds]
        outs = [d for d, kinds in edges.items() if 'out' in kinds]
        if ins and outs and not any(opposite[d] in outs for d in ins) and not spec.get('adjacent_areas_reason'):
            problems.append('adjacent input/output edges need adjacent_areas_reason')
    return problems


def acceptance(spec, family=None):
    """Explicit effective limits. Legacy exceptions must be declared in the family, never implicit."""
    family = family or {}
    return {**{'triangle_multiplier': 1.0, 'exclude_port_band_surface': False,
                 'legibility': family.get('legibility_enforcement', 'strict')},
                **family.get('acceptance', {}), **spec.get('acceptance', {})}


def contract_problems(spec, family=None):
    problems = []
    kind = spec.get('kind', 'module')
    if kind not in ASSET_KINDS: problems.append('unknown asset kind ' + str(kind))
    mount = spec.get('mount')
    if kind in ('attachment', 'slot_section') and not mount:
        problems.append(kind + ' requires a mount contract')
    if kind in ('attachment', 'slot_section') and (spec.get('ports') or spec.get('port_areas')):
        problems.append('mounted parts use host services, not ground-edge ports')
    anchors = ([dict(mount, id='Mount')] if mount else []) + spec.get('sockets', [])
    seen = set()
    for anchor in anchors:
        name = anchor.get('id', '')
        if not ID.fullmatch(name) or name in seen: problems.append('invalid/duplicate mount/socket id')
        seen.add(name)
        if not anchor.get('interface') or not vector(anchor.get('position')) or not vector(anchor.get('rotation_deg', [0,0,0])):
            problems.append('mount/socket needs interface, position and rotation_deg')
        if name != 'Mount':
            box = anchor.get('clearance', {})
            if not vector(box.get('min')) or not vector(box.get('max')) or any(a >= b for a,b in zip(box.get('min', []), box.get('max', []))):
                problems.append('socket needs a positive clearance box in socket-local metres')
            for extension in anchor.get('component_clearances', []):
                if not ID.fullmatch(str(extension.get('part_id', ''))) or not ID.fullmatch(str(extension.get('group', ''))):
                    problems.append('component clearance needs explicit part_id and group')
                if not vector(extension.get('min')) or not vector(extension.get('max')) or any(a >= b for a,b in zip(extension.get('min', []), extension.get('max', []))):
                    problems.append('component clearance needs a positive box')
                if not extension.get('reason'): problems.append('component clearance needs an engineering reason')
    motion = spec.get('motion', 'articulated' if spec.get('moving_groups') else 'static')
    if motion not in ('static', 'articulated', 'animated'): problems.append('motion must be static, articulated or animated')
    if motion == 'static' and spec.get('moving_groups'): problems.append('static asset declares moving groups')
    if motion == 'animated' and not spec.get('animation'): problems.append('animated asset requires animation keys/loops and state poses')
    if spec.get('animation') and motion != 'animated': problems.append('animation requires motion: animated')
    limits = acceptance(spec, family)
    multiplier = limits.get('triangle_multiplier')
    if not isinstance(multiplier, (int,float)) or not math.isfinite(multiplier) or multiplier < 1:
        problems.append('triangle_multiplier must be finite and at least 1')
    if limits.get('legibility') not in ('strict', 'report'): problems.append('acceptance legibility must be strict or report')
    if (multiplier != 1 or limits.get('exclude_port_band_surface') or limits.get('legibility') == 'report') and not limits.get('reason'):
        problems.append('non-default acceptance limits require a reason')
    if spec.get('ladder') and limits.get('legibility')=='strict':
        if not isinstance(spec.get('hero'),dict) or 'accent_objects' not in spec: problems.append('strict ladder acceptance requires measured hero objects and accent_objects (may be empty)')
    if 'accent_objects' in spec and (not isinstance(spec['accent_objects'],list) or any(not isinstance(p,str) or not p for p in spec['accent_objects']) or len(set(spec['accent_objects']))!=len(spec['accent_objects'])): problems.append('accent_objects must be distinct nonempty prefixes')
    allowed_runtime={'frame_p50_ms','frame_p95_ms','scene_draw_calls_max','visible_draw_call_delta','scene_primitives_max','texture_memory_bytes'}
    for key,value in spec.get('runtime_budget',{}).items():
        if key not in allowed_runtime or not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value) or value<=0: problems.append('runtime_budget needs known positive numeric limits: '+key)
    if 'hero' in spec and isinstance(spec['hero'], dict):
        if not spec['hero'].get('objects'): problems.append('hero needs object prefixes for measured bounds')
        if spec['hero'].get('growth_axis','max') not in ('x','y','z','max'): problems.append('hero growth_axis must be x, y, z or max')
    return problems
