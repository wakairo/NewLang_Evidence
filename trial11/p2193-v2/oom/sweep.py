"""P-only local allocator recovery observation on known legal input."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

compiler, source, output = map(lambda s: Path(s).resolve(), sys.argv[1:4])
output.mkdir(parents=True, exist_ok=True)
source_sha = hashlib.sha256(source.read_bytes()).hexdigest()
sentinel = b'unchanged existing output\n'


def one(mode, ordinal):
    with tempfile.TemporaryDirectory(prefix='p2193-oom-', dir=output) as scratch:
        root = Path(scratch)
        named = root / 'existing.c'
        receipt = root / 'receipt'
        named.write_bytes(sentinel)
        flags = {'check': ['--check'], 'stdout': [], 'named': ['--emit-c17-to', named]}[mode]
        env = dict(os.environ, LC_ALL='C', P2193_ALLOCATION_RECEIPT=str(receipt),
                   P2193_ALLOCATION_ORDINAL=str(ordinal))
        proc = subprocess.run([compiler, *flags, source], env=env, capture_output=True)
        raw = receipt.read_text()
        match = re.search(r'allocations=(\d+) requested=\d+ reached=(\d+)', raw)
        return (proc.returncode, proc.stdout, proc.stderr, named.read_bytes(),
                sorted(p.name for p in root.iterdir()), raw, int(match[1]), bool(int(match[2])))


modes = ('check', 'stdout', 'named')
baselines = {mode: one(mode, 0) for mode in modes}
for mode, (status, stdout, stderr, named, files, receipt, count, _) in baselines.items():
    assert status == 0 and stderr == b'' and files == ['existing.c', 'receipt']
    (output / f'{mode}-baseline.json').write_text(json.dumps(dict(source_sha256=source_sha,
               allocations=count, stdout_sha256=hashlib.sha256(stdout).hexdigest(),
               named_sha256=hashlib.sha256(named).hexdigest()), indent=2)+'\n')


def verify(task):
    mode, ordinal = task
    status, stdout, stderr, named, files, raw, count, reached = one(mode, ordinal)
    ok = status == 0
    if ok:
        assert (stdout, stderr, named, files) == baselines[mode][1:5], (task, raw)
    else:
        assert status in (1, 3, 4) and stdout == b'' and named == sentinel and files == ['existing.c', 'receipt'], (task, raw)
    if ok and reached:
        (output / f'{mode}-{ordinal}.trace').write_text(raw)
    return dict(mode=mode, ordinal=ordinal, status=status, allocations=count,
                injected=reached, output_matched=ok, stderr_bytes=len(stderr))

def ordinals(mode):
    count = baselines[mode][6]
    if sys.argv[4:] == ['--all']:
        return range(1, count + 1)
    return sorted(set(range(1, 611)) | set(range(count - 16, count + 1)))


jobs = [(mode, i) for mode in modes for i in ordinals(mode)]
with ThreadPoolExecutor(max_workers=2) as workers, (output/'outcomes.jsonl').open('w') as stream:
    for outcome in workers.map(verify, jobs):
        stream.write(json.dumps(outcome)+'\n')
        if outcome['output_matched'] and outcome['injected']:
            print(outcome, flush=True)
