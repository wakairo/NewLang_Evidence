import csv
import os
from pathlib import Path
import re
import subprocess
import sys

mode, program = sys.argv[1:]
inputs = Path('inputs')
reports = Path(mode)
reports.mkdir(exist_ok=True)
sentinel = b'Preserve existing output.\n'
with (reports / 'results.tsv').open('w', newline='') as table:
    writer = csv.writer(table, delimiter='\t', lineterminator='\n')
    writer.writerow(('input', 'entry', 'status', 'first_diagnostic', 'output'))
    for source in sorted([*inputs.glob('*.nl'), *inputs.glob('*.pank')]):
        for entry in ('check', 'c17'):
            dest = reports / f'{source.stem}.c'
            if entry == 'c17':
                dest.write_bytes(sentinel)
                args = ('--emit-c17-to', dest)
            else:
                args = ('--check',)
            result = subprocess.run((program, *args, source), capture_output=True,
                                    env=dict(os.environ, LC_ALL='C'))
            log = result.stderr + result.stdout
            (reports / f'{source.stem}.{entry}.log').write_bytes(log)
            first = re.search(rb'(?:error|warning)\([^\n]*?\)\[([^\]]*)\]', log)
            output = '-' if entry == 'check' else ('preserved' if dest.read_bytes() == sentinel else 'generated')
            writer.writerow((source.name, entry, result.returncode,
                             first[1].decode('ascii') if first else '-', output))
            assert entry != 'c17' or (result.returncode == 0) == (output == 'generated')
