"""Compile both ordinary C outputs for the public cases whose C differs."""
from concurrent.futures import ThreadPoolExecutor
import csv
import json
import os
from pathlib import Path
import subprocess

root = Path.cwd()
root_out = root / 'changed-native'
root_out.mkdir()
targets = set(json.loads((root / 'aggregate.json').read_text())['emit_pairs']
              ['different_c_hashes_on_both_successes'])
with (root / 'historical-inputs.tsv').open() as inv:
    inputs = [r for r in csv.DictReader(inv, delimiter='\t') if r['subject'] in targets]
assert len(inputs) == 28

def check(item):
    sample = item['blob'][:16]
    directory = root_out / sample
    directory.mkdir()
    output = {'subject': item['subject'], 'sample': sample}
    sample_path = root / 'corpus' / (sample + '.nl')
    for side in ('base','head'):
        binary = root / f'build-{side}/newlangc'
        result = {}
        output[side] = result
        generated = directory / f'{side}.c'
        program = directory / side
        for name, args in (
            ('emit', [binary, '--emit-c17-to', generated, sample_path]),
            ('compile', ['gcc-14','-std=c17','-pedantic-errors','-O0',generated,'-o',program]),
            ('run', [program]),
        ):
            with (directory / f'{side}.{name}.stdout').open('wb') as out, (directory / f'{side}.{name}.stderr').open('wb') as err:
                try:
                    proc = subprocess.run(args, cwd=directory, stdout=out, stderr=err,
                                          stdin=subprocess.DEVNULL, env=dict(os.environ, LC_ALL='C'),
                                          timeout=30 if name != 'run' else 5)
                    result[name] = proc.returncode
                except subprocess.TimeoutExpired:
                    result[name] = 'timeout'
            if result[name] != 0:
                break
    output['stdout_equal'] = all((directory / f'{side}.run.stdout').exists() for side in ('head','base')) and (
        (directory / 'base.run.stdout').read_bytes() == (directory / 'head.run.stdout').read_bytes())
    output['stderr_equal'] = all((directory / f'{side}.run.stderr').exists() for side in ('head','base')) and (
        (directory / 'base.run.stderr').read_bytes() == (directory / 'head.run.stderr').read_bytes())
    return output

with (root_out / 'results.jsonl').open('w') as log, ThreadPoolExecutor(max_workers=2) as pool:
    for result in pool.map(check, inputs):
        print(json.dumps(result), file=log, flush=True)
