"""Run one local build or CTest phase with a shared-space floor."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import signal
from subprocess import Popen, STDOUT, TimeoutExpired
import sys
from time import monotonic

records = Path(__file__).resolve().parent
phase = sys.argv[1]
argv = sys.argv[2:]
assert phase in ('build', 'ctest') and argv
floor = 350 * 1024**2


def utc():
    return datetime.now(timezone.utc).isoformat()


with ((records / f'{phase}.log').open('x') as output,
      (records / f'{phase}-space.jsonl').open('x') as space):
    def observe(event):
        free = shutil.disk_usage('/workspace').free
        json.dump({'utc': utc(), 'event': event, 'free_bytes': free}, space)
        space.write('\n')
        space.flush()
        return free

    if observe('preflight') < floor:
        raise SystemExit('Shared workspace is below the 350 MiB floor')
    start = monotonic()
    with Popen(argv, stdout=output, stderr=STDOUT, start_new_session=True) as child:
        stopped_for_disk = False
        while child.poll() is None:
            if observe('running') < floor:
                os.killpg(child.pid, signal.SIGINT)
                stopped_for_disk = True
                break
            try:
                child.wait(timeout=15)
            except TimeoutExpired:
                pass
        result = child.wait()
    observe('finish')
    summary = {'utc': utc(), 'argv': argv, 'elapsed_s': monotonic() - start,
               'exit': result, 'stopped_for_disk': stopped_for_disk}
    (records / f'{phase}-status.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary), flush=True)
    raise SystemExit(result if result >= 0 else 128 - result)
