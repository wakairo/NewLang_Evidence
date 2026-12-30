#!/usr/bin/env python3
"""Measure the normal CHECK and named C17 entry points for the nine public reproductions."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('compiler', type=Path)
p.add_argument('--baseline', action='store_true')
args = p.parse_args()
root = Path(__file__).resolve().parent
compiler = args.compiler.resolve()
pattern = re.compile(r'error\([^)]*\)\[([^]]+)\]')
print('source', 'check', 'check-code', 'c17', 'c17-code', 'preexisting-output', sep='\t')
with tempfile.TemporaryDirectory() as temp:
    for row in (root/'inputs.tsv').read_text().splitlines():
        name, _, expected = row.split('\t')
        source = root/'inputs'/f'{name}.nl'
        output = Path(temp)/'output.c'
        marker = b'preserve\n'
        output.write_bytes(marker)
        check = subprocess.run([compiler, '--check', source], capture_output=True, text=True)
        c17 = subprocess.run([compiler, '--emit-c17-to', output, source], capture_output=True, text=True)
        observed = []
        for result in (check,c17):
            found = pattern.findall(result.stdout+result.stderr)
            observed.append((result.returncode, found[0] if found else '-'))
        preserved = output.read_bytes()==marker
        if args.baseline:
            assert observed==[(3,expected),(3,expected)] and preserved, (name,observed,preserved)
        if c17.returncode:
            assert preserved, name
        print(name, *observed[0], *observed[1], preserved, sep='\t')
