#!/usr/bin/env python3
"""Runs one heavy job (Blender, Godot, tests) without endangering the computer.

  careful.py [--cap SECONDS] -- COMMAND...     wait for room and for the job before it, then run at low priority and watch
  careful.py --show                            print the figures once
  careful.py --watch [--every 30]              log the figures until locked memory passes the limit, then end with a message

Why: this Mac crashed on 22 and 23 December 2026 when memory locked by the system ("wired") reached 22.5 of 24 GB. Nothing gives
that memory back but a restart. So the guard never starts a job above WIRED_START, stops its own job above WIRED_STOP, and stops it
too when almost no memory is free. Only one careful job runs at a time, whoever starts it. It never touches a program it did not start.
Exit code 75: no room, or stopped by the guard. The command's own exit code otherwise.
"""
import argparse, fcntl, json, os, re, signal, subprocess, sys, tempfile, time
from pathlib import Path

WIRED_START, WIRED_STOP = 18.5, 20.0        # GB
FREE_START, FREE_STOP = 10, 4               # per cent of memory that the system could still hand out
LOAD_START = 1.0                            # runnable programs for each processor core
PLACE = Path(os.environ.get('CAREFUL_WORK', tempfile.gettempdir()))
LOG, LOCK = PLACE/'rebirth-careful.jsonl', PLACE/'rebirth-careful.lock'


def text(*command):
    return subprocess.run(command, capture_output=True, text=True).stdout


def figures():
    pages = int(re.search(r'Pages wired down:\s+(\d+)', text('vm_stat')).group(1))
    free, pressure, size = (int(x) for x in text('sysctl', '-n', 'kern.memorystatus_level', 'kern.memorystatus_vm_pressure_level', 'hw.pagesize').split())
    gpu = text('ioreg', '-r', '-d', '1', '-w', '0', '-c', 'IOAccelerator')
    pick = lambda name: int((re.search(rf'"{re.escape(name)}"=(\d+)', gpu) or [0, 0])[1])
    swap = re.search(r'used = ([\d.]+)M', text('sysctl', 'vm.swapusage'))
    return dict(at=time.strftime('%H:%M:%S'), wired=round(pages*size/2**30, 2), free=free, pressure=pressure, swap=round(float(swap.group(1))/1024, 1),
                load=round(os.getloadavg()[0]/os.cpu_count(), 2), gpu=pick('Device Utilization %'), gpu_memory=round(pick('In use system memory')/2**30, 2))


def note(row):
    with LOG.open('a') as f: f.write(json.dumps(row)+'\n')


def room(f):
    return [why for bad, why in ((f['wired'] > WIRED_START, 'locked memory'), (f['free'] < FREE_START, 'free memory'), (f['load'] > LOAD_START, 'processor')) if bad]


def run(command, cap, patience):
    with LOCK.open('w') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX); start = time.time(); before = figures()
        while why := room(before):
            if before['wired'] > WIRED_START: print('CAREFUL no start: locked memory', before['wired'], 'GB. Only a restart of the Mac frees it.', file=sys.stderr); return 75
            if time.time()-start > patience: print('CAREFUL no start after', patience, 's:', ', '.join(why), before, file=sys.stderr); return 75
            time.sleep(5); before = figures()
        began = time.time(); job = subprocess.Popen(['nice', '-n', '10', *command], start_new_session=True); worst = dict(before); tight = 0; stopped = None
        def stop(reason):
            for sign in (signal.SIGTERM, signal.SIGKILL):
                try: os.killpg(job.pid, sign)
                except ProcessLookupError: break
                try: job.wait(8); break
                except subprocess.TimeoutExpired: pass
            return reason
        try:
            while job.poll() is None:
                try: job.wait(2); break
                except subprocess.TimeoutExpired: pass
                now = figures(); worst = {k: (min if k == 'free' else max)(worst[k], now[k]) for k in now}
                tight = tight+1 if now['free'] < FREE_STOP or now['pressure'] >= 4 else 0
                if now['wired'] > WIRED_STOP: stopped = stop('locked memory')
                elif tight >= 3: stopped = stop('free memory')
                elif time.time()-began > cap: stopped = stop('time')
        except KeyboardInterrupt: stopped = stop('interrupted')
        after = figures(); note(dict(job=' '.join(command)[:160], seconds=round(time.time()-began), waited=round(began-start), before=before, worst=worst, after=after, code=job.returncode, stopped=stopped))
        if stopped: print('CAREFUL stopped its job:', stopped, worst, file=sys.stderr); return 75
        return job.returncode


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('--cap', type=float, default=900); p.add_argument('--patience', type=float, default=600); p.add_argument('--show', action='store_true'); p.add_argument('--watch', action='store_true')
p.add_argument('--every', type=float, default=30); p.add_argument('command', nargs=argparse.REMAINDER)
if __name__ == '__main__':
    a = p.parse_args()
    if a.show: print(json.dumps(figures()))
    elif a.watch:
        while (now := figures())['wired'] < WIRED_START-.5: note(now); time.sleep(a.every)
        print('CAREFUL watch: locked memory has reached', now['wired'], 'GB', now)
    else:
        command = a.command[1:] if a.command[:1] == ['--'] else a.command
        if not command: p.error('no command')
        sys.exit(run(command, a.cap, a.patience))
