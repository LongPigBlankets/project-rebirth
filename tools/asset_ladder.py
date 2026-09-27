"""Explicit contiguous ladder prefixes for incremental asset approval."""
import json
from pathlib import Path


def prefix_scope(project, through, routes):
    project = Path(project)
    registry = json.loads((project / 'data/catalog/ladders.json').read_text())['ladders']
    ladder = next((l for l in registry if any(r['building'] == through for r in l['rungs'])), None)
    if ladder is None:
        raise ValueError('Unknown ladder endpoint: ' + through)
    endpoint = next(r for r in ladder['rungs'] if r['building'] == through)
    if endpoint.get('alternative_to'):
        raise ValueError('A ladder prefix must end on a main rung')
    included = [r['building'] for r in ladder['rungs'] if r['grade'] <= endpoint['grade']]
    deferred = [r['building'] for r in ladder['rungs'] if r['grade'] > endpoint['grade']]
    installed = {r['id'] for r in json.loads((project / 'data/catalog/buildings.json').read_text())}
    if installed.intersection(deferred):
        raise ValueError('Use the full ladder: a later rung is already installed')
    if through not in routes or not set(routes).issubset(included):
        raise ValueError('Scoped preview routes must include the endpoint and stay within its ladder prefix')
    # Stage every predecessor, including installed ones, so strict contracts, metrics,
    # and captures are all tested through the same candidate path.
    if set(routes) != set(included):
        raise ValueError('Ladder prefix needs every preceding rung staged: ' + ', '.join(sorted(set(included) - set(routes))))
    return {'mode': 'prefix', 'ladder': ladder['id'], 'through': through,
            'included': included, 'deferred': deferred}
