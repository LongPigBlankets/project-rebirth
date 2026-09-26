"""One expensive asset job per host/user, including across Git worktrees."""
from contextlib import contextmanager
from functools import wraps
import fcntl
import os
from pathlib import Path
import sys
import tempfile


@contextmanager
def host_job(label):
    path = Path(tempfile.gettempdir()) / ('rebirth-asset-render-%s.lock' % os.getuid())
    with path.open('a+') as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Waiting for the shared Blender/Godot queue: '+label, file=sys.stderr, flush=True)
            fcntl.flock(stream, fcntl.LOCK_EX)
        try:
            stream.seek(0); stream.truncate()
            stream.write('%s %s\n' % (os.getpid(), label)); stream.flush()
            yield
        finally:
            fcntl.flock(stream, fcntl.LOCK_UN)


def serialize_execute(function):
    @wraps(function)
    def wrapped(argv=None):
        arguments = sys.argv[1:] if argv is None else argv
        if '--execute' not in arguments:
            return function(argv)
        with host_job(Path(sys.argv[0]).name):
            return function(argv)
    return wrapped
