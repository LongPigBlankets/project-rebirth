#!/usr/bin/env python3
"""Check tools/candidates/*.json (spec v2) and data/catalog/ladders.json before Blender starts.

    python3 tools/validate_specs.py            # everything; exit 1 on any error
    python3 tools/validate_specs.py burner_g2  # one candidate, its family and its ladder
    python3 tools/validate_specs.py --fix      # mechanical migration to spec v2, then validate

Errors: unknown industry or tech_level; a candidate that names a ladder without being one of its registered
rungs, or that has no "ladder" field at all; a port class that is not in style_tokens.json, a port height
off its class tiers, or a port not on the footprint edge it faces; a rung whose footprint or ports
differ from its ladder contract without a declared contract_delta; grade or tech_level decreasing
along a ladder; a budget shrinking along a ladder (unless the footprint shrinks too); a missing builder
file; a catalog building whose ports differ from its candidate spec. tools/asset-build runs this for
the route it is about to build.
"""
import argparse
import copy
import json
from pathlib import Path
import sys
import asset_contract
import asset_motion

PROJECT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent / 'blender'))
import tokens as token_module  # noqa: E402

FAMILY_KEYS = ('family', 'builder', 'factory', 'static_group', 'install_dir', 'source_dir', 'candidates')
CANDIDATE_KEYS = ('id', 'name', 'industry', 'tech_level', 'footprint', 'height_max', 'budget', 'ports')
BUDGET_KEYS = ('near', 'medium', 'far', 'surfaces')
PORT_KEYS = ('id', 'offset', 'direction', 'kind', 'transport_class', 'height')
DIRECTIONS = {'north': (0, -1), 'east': (1, 0), 'south': (0, 1), 'west': (-1, 0)}
KINDS = ('in', 'out', 'two_way', 'utility')
STYLE_ENFORCEMENT = ('strict', 'report')   # strict defaults; legacy exceptions are declared in family acceptance
CONTRACT_FIELDS = ('offset', 'direction', 'kind', 'transport_class', 'height')
DELTA_KEYS = ('reason', 'footprint', 'add_ports', 'remove_ports', 'rename_ports', 'change_ports', 'site', 'port_areas')


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, scope, message):
        self.errors.append((scope, message))

    def warn(self, scope, message):
        self.warnings.append((scope, message))


def load_families(project):
    families = []
    for path in sorted(Path(project, 'tools/candidates').glob('*.json')):
        families.append((path, json.loads(path.read_text())))
    return families


def load_ladders(project):
    path = Path(project, 'data/catalog/ladders.json')
    return json.loads(path.read_text())['ladders'] if path.is_file() else []


def load_catalog(project):
    path = Path(project, 'data/catalog/buildings.json')
    return {row['id']: row for row in json.loads(path.read_text())} if path.is_file() else {}


# -------------------------------------------------------------------- candidates
def check_port(report, scope, port, footprint, tokens):
    for key in PORT_KEYS:
        if key not in port:
            report.error(scope, 'port %s lacks "%s"' % (port.get('id', '?'), key))
            return
    pid = port['id']
    if port['direction'] not in DIRECTIONS:
        report.error(scope, 'port %s: unknown direction %r' % (pid, port['direction']))
        return
    if port['kind'] not in KINDS:
        report.error(scope, 'port %s: unknown kind %r' % (pid, port['kind']))
    for problem in tokens.port_problems(port):
        report.error(scope, problem)
    x, z = port['offset']
    width, depth = footprint
    if not (0 <= x < width and 0 <= z < depth):
        report.error(scope, 'port %s: offset %s is outside the %dx%d footprint' % (pid, port['offset'], width, depth))
        return
    dx, dz = DIRECTIONS[port['direction']]
    on_edge = (dx == 1 and x == width - 1) or (dx == -1 and x == 0) or (dz == 1 and z == depth - 1) or (dz == -1 and z == 0)
    if not on_edge:
        report.error(scope, 'port %s: tile %s is not on the %s edge it faces' % (pid, port['offset'], port['direction']))


def check_candidate(report, entry, family, tokens, ladder_ids, registered=None, family_has_rungs=False):
    registered = registered or {}
    scope = str(entry.get('id', '?'))
    if 'category' in entry:
        report.error(scope, '"category" was renamed to "industry" in spec v2 (run tools/validate_specs.py --fix)')
    missing = [key for key in CANDIDATE_KEYS if key not in entry]
    if missing:
        report.error(scope, 'missing fields: ' + ', '.join(missing))
        return
    if entry['industry'] not in tokens.industries:
        report.error(scope, 'unknown industry %r (style_tokens.json has %s)' % (entry['industry'], ', '.join(tokens.industries)))
    if str(entry['tech_level']) not in tokens.tech_levels or not isinstance(entry['tech_level'], int):
        report.error(scope, 'unknown tech_level %r (an integer 1-5)' % (entry['tech_level'],))
    footprint = entry['footprint']
    if not (isinstance(footprint, list) and len(footprint) == 2 and all(isinstance(v, int) and v > 0 for v in footprint)):
        report.error(scope, 'footprint must be [width, depth] in whole tiles')
        return
    budget = entry['budget']
    if any(key not in budget for key in BUDGET_KEYS):
        report.error(scope, 'budget needs ' + ', '.join(BUDGET_KEYS))
    elif not budget['near'] > budget['medium'] > budget['far'] > 0:
        report.error(scope, 'budget must decrease near > medium > far')
    seen = set()
    for port in entry['ports']:
        if port.get('id') in seen:
            report.error(scope, 'duplicate port id %s' % port.get('id'))
        seen.add(port.get('id'))
        check_port(report, scope, port, footprint, tokens)
    for problem in asset_contract.port_problems(entry, tokens.data) + asset_contract.contract_problems(entry, family) + asset_motion.problems(entry):
        report.error(scope, problem)
    ladder = entry.get('ladder')
    if 'ladder' not in entry:
        report.error(scope, 'no "ladder" field: name the ladder id, or write null for a building that is on no ladder')
    elif ladder is None:
        if 'grade' in entry and entry['grade'] is not None:
            report.error(scope, 'grade without a ladder')
        if family_has_rungs:
            report.warn(scope, 'on no ladder, although other candidates of this family are rungs: a new rung must name its ladder')
    elif ladder not in ladder_ids:
        report.error(scope, 'ladder %r is not in data/catalog/ladders.json' % (ladder,))
    elif not isinstance(entry.get('grade'), int):
        report.error(scope, 'a ladder rung needs an integer grade')
    elif scope not in registered.get(ladder, {}):
        report.error(scope, 'says it is G%d of the %s ladder, but data/catalog/ladders.json lists no such rung; register it there so its contract, grade and tech_level order are checked' % (entry['grade'], ladder))
    high = tokens.data.get('height_classes', {}).get('high')
    enclosable = entry.get('enclosable')
    if enclosable is None:
        report.warn(scope, 'no "enclosable" flag (doc 08: can a generated roof cover this module?)')
    elif not isinstance(enclosable, bool):
        report.error(scope, 'enclosable must be true or false')
    elif enclosable and high and float(entry['height_max']) > high:
        report.error(scope, 'enclosable, but height_max %.1f exceeds the high roof class %.1f m' % (entry['height_max'], high))
    half_x, half_z = footprint[0], footprint[1]  # tiles are 2 m, so half extents in metres equal the tile counts
    if 'tall_elements' not in entry:
        report.warn(scope, 'no "tall_elements" (far-zoom cue and roof cutouts; doc 02 and doc 08)')
    for element in entry.get('tall_elements', []):
        if any(key not in element for key in ('name', 'x', 'z', 'radius', 'height')):
            report.error(scope, 'tall_elements entries need name, x, z, radius, height')
            continue
        if abs(element['x']) + element['radius'] > half_x + 1e-6 or abs(element['z']) + element['radius'] > half_z + 1e-6:
            report.error(scope, 'tall element %s lies outside the footprint' % element['name'])
        if element['height'] > float(entry['height_max']) + 1e-6:
            report.error(scope, 'tall element %s is higher than height_max' % element['name'])
    for waiver in entry.get('material_waivers', []):
        if not waiver.get('reason') or waiver.get('material') not in tokens.all_materials():
            report.error(scope, 'material_waivers entries need a reason and a material token from style_tokens.json')
        else:
            report.warn(scope, 'material waiver: %s outside its technology levels (%s)' % (waiver['material'], waiver['reason']))
    overrides = entry.get('coverage_overrides')
    if overrides is not None:
        unknown = [key for key in overrides if key not in ('reason', 'paint_share', 'accent_share', 'signal_red_max')]
        if unknown or not overrides.get('reason'):
            report.error(scope, 'coverage_overrides takes paint_share, accent_share, signal_red_max and a reason')
        else:
            report.warn(scope, 'coverage override: %s (%s)' % (', '.join('%s %s' % (k, v) for k, v in overrides.items() if k != 'reason'), overrides['reason']))
    required = tokens.tech_levels.get(str(entry['tech_level']), {}).get('required_accents', [])
    for waiver in entry.get('accent_waivers', []):
        if not waiver.get('reason') or waiver.get('accent') not in required:
            report.error(scope, 'accent_waivers entries need a reason and an accent this TL requires (%s)' % ', '.join(required))


def check_family(report, path, family, tokens, project, ladder_ids, only=None, registered=None):
    scope = path.name
    missing = [key for key in FAMILY_KEYS if key not in family]
    if missing:
        report.error(scope, 'missing family fields: ' + ', '.join(missing))
        return
    if family['factory'] not in token_module.FACTORIES:
        report.error(scope, 'unknown factory %r' % family['factory'])
    if not Path(project, 'tools/blender', family['builder']).is_file():
        report.error(scope, 'builder tools/blender/%s does not exist' % family['builder'])
    for flag in ('style_enforcement', 'legibility_enforcement'):
        if family.get(flag, 'strict') not in STYLE_ENFORCEMENT:
            report.error(scope, flag + ' must be one of ' + ', '.join(STYLE_ENFORCEMENT))
    if family.get('style_enforcement') == 'report':
        report.warn(scope, 'style_enforcement is "report": this family builds and previews with style problems; remove the flag once it is migrated')
    has_rungs = any(entry.get('ladder') for entry in family['candidates'])
    for entry in family['candidates']:
        if only is None or entry.get('id') in only:
            check_candidate(report, entry, family, tokens, ladder_ids, registered, has_rungs)


# -------------------------------------------------------------------- ladders
def apply_delta(report, scope, contract, delta):
    """Contract after a rung's declared changes. Deltas accumulate up the ladder."""
    contract = copy.deepcopy(contract)
    unknown = [key for key in delta if key not in DELTA_KEYS]
    if unknown:
        report.error(scope, 'unknown contract_delta keys: ' + ', '.join(unknown))
    if not delta.get('reason'):
        report.error(scope, 'contract_delta needs a "reason" the build menu can show')
    if 'footprint' in delta:
        contract['footprint'] = delta['footprint']
    if 'port_areas' in delta:
        contract['port_areas'] = copy.deepcopy(delta['port_areas'])
    if 'site' in delta:
        contract['site'] = delta['site']
    ports = {port['id']: port for port in contract['ports']}
    for pid in delta.get('remove_ports', []):
        if ports.pop(pid, None) is None:
            report.error(scope, 'contract_delta removes %s, which the contract does not have' % pid)
    for old, new in delta.get('rename_ports', {}).items():
        if old not in ports:
            report.error(scope, 'contract_delta renames %s, which the contract does not have' % old)
            continue
        ports[new] = dict(ports.pop(old), id=new)
    for pid, changes in delta.get('change_ports', {}).items():
        if pid not in ports:
            report.error(scope, 'contract_delta changes %s, which the contract does not have' % pid)
            continue
        ports[pid] = dict(ports[pid], **changes)
    for port in delta.get('add_ports', []):
        if not isinstance(port, dict) or any(key not in port for key in PORT_KEYS):
            report.error(scope, 'contract_delta add_ports entries are full port definitions')
            continue
        ports[port['id']] = port
    contract['ports'] = list(ports.values())
    return contract


def compare_contract(report, scope, contract, building, source):
    if list(building.get('footprint', [])) != list(contract['footprint']):
        report.error(scope, '%s footprint %s differs from the ladder contract %s (declare a contract_delta)' % (source, building.get('footprint'), contract['footprint']))
    if building.get('port_areas', []) != contract.get('port_areas', []):
        report.error(scope, source + ' connector areas differ from the ladder contract (declare contract_delta.port_areas)')
    expected = {port['id']: port for port in contract['ports']}
    actual = {port['id']: port for port in building.get('ports', [])}
    for pid in sorted(set(actual) - set(expected)):
        report.error(scope, '%s port %s is not in the ladder contract (declare it under contract_delta.add_ports)' % (source, pid))
    for pid in sorted(set(expected) - set(actual)):
        report.error(scope, '%s lacks the contract port %s (declare contract_delta.remove_ports or rename_ports)' % (source, pid))
    for pid in sorted(set(expected) & set(actual)):
        for field in CONTRACT_FIELDS:
            if actual[pid].get(field) != expected[pid].get(field):
                report.error(scope, '%s port %s %s is %s, the ladder contract says %s' % (source, pid, field, actual[pid].get(field), expected[pid].get(field)))


def check_ladders(report, ladders, specs, catalog, tokens, only=None):
    ids = set()
    claimed = {}
    for ladder in ladders:
        lid = ladder.get('id', '?')
        scope = 'ladder ' + lid
        if lid in ids:
            report.error(scope, 'duplicate ladder id')
        ids.add(lid)
        if only is not None and not any(rung.get('building') in only for rung in ladder.get('rungs', [])):
            continue
        if ladder.get('industry') not in tokens.industries:
            report.error(scope, 'unknown industry %r' % ladder.get('industry'))
        contract = ladder.get('contract', {})
        if 'footprint' not in contract or 'ports' not in contract:
            report.error(scope, 'contract needs footprint and ports')
            continue
        for problem in asset_contract.port_problems(contract, tokens.data):
            report.error(scope, problem)
        for port in contract['ports']:
            check_port(report, scope, port, contract['footprint'], tokens)
        previous = None
        before_previous = contract  # the contract an alternative to the previous rung starts from
        names = set()
        for rung in ladder.get('rungs', []):
            building_id = rung.get('building')
            rscope = '%s G%s %s' % (scope, rung.get('grade'), building_id)
            if building_id in claimed:
                report.error(rscope, 'already a rung of ladder ' + claimed[building_id])
            claimed[building_id] = lid
            spec = specs.get(building_id)
            building = catalog.get(building_id)
            if spec is None and building is None:
                report.error(rscope, 'building is neither in data/catalog/buildings.json nor in tools/candidates')
                continue
            if rung.get('type_name') in names:
                report.error(rscope, 'type_name %r repeats on this ladder' % rung.get('type_name'))
            names.add(rung.get('type_name'))
            alternative = bool(rung.get('alternative_to'))
            if previous is not None:
                if alternative:
                    if rung['grade'] != previous['grade']:
                        report.error(rscope, 'an alternative shares the grade of the rung it replaces')
                elif rung['grade'] <= previous['grade']:
                    report.error(rscope, 'grade must increase along the ladder')
                if rung['tech_level'] < previous['tech_level']:
                    report.error(rscope, 'tech_level %d is lower than the rung before it (%d)' % (rung['tech_level'], previous['tech_level']))
            base = before_previous if alternative else contract
            rung_contract = apply_delta(report, rscope, base, rung['contract_delta']) if 'contract_delta' in rung else base
            if spec is not None:
                if spec.get('ladder') != lid or spec.get('grade') != rung['grade']:
                    report.error(rscope, 'spec says ladder %r grade %r' % (spec.get('ladder'), spec.get('grade')))
                if spec.get('tech_level') != rung['tech_level']:
                    report.error(rscope, 'spec tech_level %r differs from the ladder registry (%r)' % (spec.get('tech_level'), rung['tech_level']))
                if spec.get('industry') != ladder.get('industry'):
                    report.error(rscope, 'spec industry %r differs from the ladder (%r)' % (spec.get('industry'), ladder.get('industry')))
                compare_contract(report, rscope, rung_contract, spec, 'spec')
                before = previous and specs.get(previous['building'])
                same_size = before and spec['footprint'][0] * spec['footprint'][1] >= before['footprint'][0] * before['footprint'][1]
                if before and same_size and not alternative and spec['budget']['near'] < before['budget']['near']:
                    report.error(rscope, 'near budget %d is smaller than the rung before it (%d)' % (spec['budget']['near'], before['budget']['near']))
            if building is not None and building.get('ports') is not None:
                compare_contract(report, rscope, rung_contract, building, 'catalog')
            if not alternative:
                before_previous = contract
                contract = rung_contract
                previous = rung
    return ids


def check_catalog_matches_specs(report, specs, catalog, only=None):
    """A building that is both installed and specified must agree on footprint and ports."""
    for building_id, spec in specs.items():
        building = catalog.get(building_id)
        if building is None or (only is not None and building_id not in only):
            continue
        compare_contract(report, building_id, {'footprint': spec['footprint'], 'ports': spec['ports'], 'port_areas': spec.get('port_areas', [])}, building, 'catalog')


# -------------------------------------------------------------------- migration
def fix(project, tokens):
    """Spec v1 -> v2, mechanical parts only: category -> industry, prose ladder -> ladder_note, ladder and
    grade from the registry, enclosable defaulted from the family. Returns the changed file names."""
    rungs = {}
    for ladder in load_ladders(project):
        for rung in ladder.get('rungs', []):
            rungs[rung['building']] = (ladder['id'], rung['grade'])
    ladder_ids = {ladder['id'] for ladder in load_ladders(project)}
    changed = []
    for path, family in load_families(project):
        before = json.dumps(family, sort_keys=True)
        for entry in family['candidates']:
            rebuilt = {}
            for key, value in entry.items():
                if key == 'category':
                    rebuilt.setdefault('industry', value)
                elif key == 'ladder' and value not in ladder_ids and value is not None:
                    rebuilt['ladder_note'] = value
                else:
                    rebuilt[key] = value
                if key == 'name':
                    # Keep the identity block together at the top of each entry.
                    ladder, grade = rungs.get(entry['id'], (None, None))
                    rebuilt['ladder'] = ladder
                    rebuilt['grade'] = grade
            if rebuilt.get('ladder') in ladder_ids and entry.get('ladder') in ladder_ids:
                rebuilt['ladder'], rebuilt['grade'] = rungs.get(entry['id'], (entry['ladder'], entry.get('grade')))
            rebuilt.setdefault('enclosable', family['family'] != 'hydro')
            entry.clear()
            entry.update(rebuilt)
        if json.dumps(family, sort_keys=True) != before:
            path.write_text(json.dumps(family, indent=2, ensure_ascii=False) + '\n')
            changed.append(path.name)
    return changed


def check_authoritative_briefs(report,project,specs,only=None):
    for path in Path(project,'docs/asset-workflow/batches/modules-2/briefs').glob('*.json'):
        for brief in json.loads(path.read_text()).get('modules',[]):
            asset_id=brief['id']
            if asset_id not in specs or (only is not None and asset_id not in only): continue
            spec=specs[asset_id]
            for key in ('footprint','height_max','ports','port_areas','kind','industry','tech_level','slot_form','switch_parts'):
                default=[] if key in ('ports','port_areas') else None
                if spec.get(key,default)!=brief.get(key,default): report.error(asset_id,'candidate '+key+' differs from authoritative '+path.name+'; regenerate the scoped packet')
            if set(spec.get('moving_groups',[]))!={group['name'] for group in brief.get('moving_groups',[])}:
                report.error(asset_id,'moving_groups differ from authoritative brief')
            if 'motion' not in spec: report.error(asset_id,'batch 2 needs an explicit static/articulated/animated motion declaration')


# -------------------------------------------------------------------- entry points
def validate(project=PROJECT, only=None):
    """Report for the whole project, or for the candidates in `only` with their families and ladders."""
    report = Report()
    tokens = token_module.load(project)
    families = load_families(project)
    ladders = load_ladders(project)
    catalog = load_catalog(project)
    specs = {}
    for path, family in families:
        for entry in family.get('candidates', []):
            if entry.get('id') in specs:
                report.error(path.name, 'candidate id %s is defined twice' % entry.get('id'))
            specs[entry.get('id')] = entry
    if only is not None:
        unknown = [name for name in only if name not in specs]
        if unknown:
            report.error('arguments', 'no candidate spec for ' + ', '.join(unknown))
    ladder_ids = {ladder.get('id') for ladder in ladders}
    registered = {ladder.get('id'): {rung.get('building'): rung for rung in ladder.get('rungs', [])} for ladder in ladders}
    for path, family in families:
        if only is None or any(entry.get('id') in only for entry in family.get('candidates', [])):
            check_family(report, path, family, tokens, project, ladder_ids, only, registered)
    check_ladders(report, ladders, specs, catalog, tokens, only)
    check_catalog_matches_specs(report, specs, catalog, only)
    check_authoritative_briefs(report,project,specs,only)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('candidates', nargs='*', help='candidate ids; default is every spec and ladder')
    parser.add_argument('--project', default=str(PROJECT))
    parser.add_argument('--fix', action='store_true', help='migrate v1 specs in place before validating')
    parser.add_argument('--json', action='store_true', help='machine-readable report')
    args = parser.parse_args(argv)
    if args.fix:
        for name in fix(args.project, token_module.load(args.project)):
            print('migrated ' + name)
    report = validate(args.project, set(args.candidates) or None)
    if args.json:
        print(json.dumps({'errors': report.errors, 'warnings': report.warnings}, indent=2))
    else:
        for scope, message in report.warnings:
            print('warning  %s: %s' % (scope, message))
        for scope, message in report.errors:
            print('ERROR    %s: %s' % (scope, message))
        print('validate_specs: %d errors, %d warnings' % (len(report.errors), len(report.warnings)))
    return 1 if report.errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
