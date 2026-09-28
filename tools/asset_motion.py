"""Deterministic pose contract shared with scripts/module_pose_model.gd.

Keys use normalised phase [0,1]. Translation/XYZ rotation/scale are local offsets from the authored
rest transform. Loops use an authoritative saved cycle counter, never wall time. Blocking holds the
provided phase and cycles; callers do not advance them. State poses override selected channels.
"""
import math
from asset_contract import STATES, vector

DEFAULTS = {'pos': [0,0,0], 'rot_deg': [0,0,0], 'scale': [1,1,1]}


def problems(spec):
    animation = spec.get('animation', {})
    if not animation: return []
    errors = []
    groups = set(spec.get('moving_groups', []))
    if animation.get('driver') not in ('recipe_progress', 'power_phase'):
        errors.append('animation.driver must be recipe_progress or power_phase')
    if not animation.get('keys') and not animation.get('loops'): errors.append('animation needs keys or loops')
    phases = []
    def poses(values):
        for name, pose in values.items():
            if name not in groups: errors.append('animation names undeclared moving group ' + name)
            if not isinstance(pose, dict): errors.append('animation pose must be an object'); continue
            for channel, value in pose.items():
                if channel == 'visible':
                    if not isinstance(value,bool): errors.append('animation visible must be boolean')
                    continue
                if channel not in DEFAULTS or not vector(value): errors.append('invalid animation channel ' + channel)
                elif channel == 'scale' and any(v <= 0 for v in value): errors.append('animation scale must stay positive')
    for key in animation.get('keys', []):
        phase = key.get('phase')
        if not isinstance(phase, (float,int)) or not math.isfinite(phase) or not 0 <= phase <= 1:
            errors.append('animation phase must be finite in [0,1]')
        else: phases.append(phase)
        poses(key.get('groups', {}))
    if phases != sorted(set(phases)): errors.append('animation keys must have unique ascending phases')
    seen_loops=set()
    for loop in animation.get('loops', []):
        if loop.get('group') in seen_loops: errors.append('one loop per group; combine its rotations')
        seen_loops.add(loop.get('group'))
        if vector(loop.get('rotation_deg')) and any(abs(v/360-round(v/360))>1e-8 for v in loop['rotation_deg']): errors.append('loop rotations must be whole turns per cycle so the sampled cycle covers every orientation')
        if loop.get('group') not in groups or not vector(loop.get('rotation_deg')): errors.append('loop needs group and rotation_deg per cycle')
    for state in ('idle','blocked','disabled'):
        if state not in animation.get('states', {}): errors.append('animation needs explicit '+state+' state pose (may be empty to hold phase)')
    for state, value in animation.get('states', {}).items():
        if state not in STATES: errors.append('unknown animation state '+state)
        poses(value)
    for rule in animation.get('clearances', []):
        if rule.get('moving') not in groups or not rule.get('against'):
            errors.append('clearance rule needs moving group and against groups')
        if any(name not in groups | {'Static'} for name in rule.get('against', [])):
            errors.append('clearance names an undeclared group')
        if rule.get('moving') in rule.get('against',[]): errors.append('clearance cannot test a group against itself')
        distance = rule.get('minimum_m', 0)
        if not isinstance(distance,(int,float)) or not math.isfinite(distance) or distance < 0:
            errors.append('clearance minimum_m must be finite and nonnegative')
    if groups and not animation.get('clearances') and not animation.get('clearance_waiver'):
        errors.append('animation needs named clearance pairs or a clearance_waiver reason')
    return errors


def sample(spec, phase, state='active', cycles=None):
    animation = spec.get('animation', {})
    phase = min(1.0, max(0.0, float(phase)))
    cycles = phase if cycles is None else float(cycles)
    result = {}
    for name in spec.get('moving_groups', []):
        pose = {}
        for channel, default in DEFAULTS.items():
            track = [(0.0, default)]
            for key in animation.get('keys', []):
                value = key.get('groups', {}).get(name, {}).get(channel)
                if value is not None:
                    if key['phase'] == 0: track = []
                    track.append((key['phase'], value))
            before = track[0]; after = track[-1]
            for point in track:
                if point[0] <= phase: before = point
                if point[0] >= phase: after = point; break
            t = 0 if after[0] <= before[0] else (phase-before[0])/(after[0]-before[0])
            pose[channel] = [a+(b-a)*t for a,b in zip(before[1],after[1])]
        # Visibility is a discrete lifecycle event, never an interpolated scale.
        pose['visible'] = True
        for key in animation.get('keys', []):
            if key['phase'] <= phase:
                pose['visible'] = key.get('groups', {}).get(name, {}).get('visible', pose['visible'])
        for loop in animation.get('loops', []):
            if loop['group'] == name:
                pose['rot_deg'] = [a+b*cycles for a,b in zip(pose['rot_deg'],loop['rotation_deg'])]
        pose.update(animation.get('states', {}).get(state, {}).get(name, {}))
        result[name] = pose
    return result


def sweep_phases(spec):
    """Sample key intervals at <=5 degrees / 5 cm / 5% scale increments, plus 1/32 cycle.

    This is a sampled swept-volume check, not a mathematical continuous-collision proof. The bounded
    density is recorded in metrics; excessively large motions fail rather than silently undersample.
    """
    keys = sorted(set([0.,1.] + [k['phase'] for k in spec.get('animation', {}).get('keys', [])]))
    result = set()
    for start, end in zip(keys, keys[1:]):
        count = max(1, math.ceil((end-start)*32))
        for state in STATES:
            a,b = sample(spec,start,state),sample(spec,end,state)
            for group in a:
                for channel,step in [('pos',.05),('rot_deg',5.),('scale',.05)]:
                    count = max(count, math.ceil(max(abs(x-y) for x,y in zip(a[group][channel],b[group][channel]))/step))
        if count > 4096: raise ValueError('Motion sweep exceeds 4096 samples per key interval; split/review this motion')
        result.update(start+(end-start)*i/count for i in range(count+1))
    return sorted(result)
