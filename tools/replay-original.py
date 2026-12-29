"""Replay the unmodified composed input and compare the published GCC traces."""
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys

compiler, source, oracle, trace, out = [Path(arg).resolve() for arg in sys.argv[1:]]
out.mkdir()
results = {}
def observe(label, args, env=None):
    proc = subprocess.run(args, cwd=out, env=env, timeout=40, capture_output=True, text=True)
    for stream in ('stdout','stderr'):
        (out / f'{label}.{stream}').write_text(getattr(proc, stream))
    line = next((line for line in proc.stderr.splitlines()
                 if re.search(r'error\([^)]*\)\[', line)), None)
    results[label] = {'exit':proc.returncode, 'first_diagnostic':line}
    return proc

for name, flag in [('check','--check'), ('audit','--audit-summaries')]:
    proc = observe(name,[compiler,flag,source])
    if proc.returncode:
        raise RuntimeError((name,proc.returncode,proc.stderr))
c = out / 'owners.c'
proc = observe('emit',[compiler,'--emit-c17-to',c,source])
if proc.returncode:
    raise RuntimeError(('emit',proc.returncode,proc.stderr))
expected = {}
with oracle.open() as inp:
    for row in csv.reader(inp, delimiter='\t'):
        if row[0] == 'gcc-14':
            _, opt, kind, serial, status, msg = row
            expected[(opt,kind,serial)] = int(status), msg.split()
choices = [('-O0','none'), ('-O2','none'), ('-O0','ASan+UBSan'), ('-O2','ASan+UBSan')]
for opt, kind in choices:
    label = opt[1:] + ('-plain' if kind == 'none' else '-san')
    program = out / label
    flags = ['gcc-14','-std=c17','-pedantic-errors',opt]
    if kind != 'none':
        flags += ['-fno-pie','-no-pie','-fsanitize=address,undefined','-fno-sanitize-recover=all']
    proc = observe(label+'-cc',[*flags,c,trace,'-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',program])
    if proc.returncode:
        raise RuntimeError(('cc',label,proc.returncode,proc.stderr))
    for serial in map(str,range(5)):
        trial = label + '-' + serial
        proc = observe(trial,[program],dict(os.environ,P2507_FAIL=serial))
        same = (proc.returncode, proc.stdout.split()) == expected[(opt,kind,serial)] and not proc.stderr
        results[trial]['matches_expected'] = same
        if not same:
            raise RuntimeError((trial,proc))
(out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
print('CHECK, C17, audit and GCC native 20/20 pass')
