"""Compare fixed tracked inputs with the ordinary and CHECK-only baselines."""

from concurrent.futures import ThreadPoolExecutor
from csv import DictReader
from pathlib import Path
import re
import runpy
import subprocess
import sys


root, compiler, reference, output = (Path(argument).resolve() for argument in sys.argv[1:])
corpus = runpy.run_path(str(root / 'ci/minimum/corpus.py'))
read_table = corpus['table']
current_table = read_table(root / 'ci/minimum/corpus.tsv')
old_table = {}
with reference.open() as stream:
    for row in DictReader(stream, delimiter='\t'):
        mode = 'check' if row['expected_rc'] == '3' else 'c17'
        old_table[row['source']] = (int(row[f'reference_{mode}_rc']), row[f'reference_{mode}_diag'])
names = corpus['inputs'](root)
assert len(names) == 2401 and set(names) == set(current_table)
assert len(old_table) == 2399 and set(old_table) < set(names)
assert set(current_table) - set(old_table) == {
    'tests/p2468/mixed_trials.nl', 'tests/p2468/named_borrowed.nl',
}
assert all(current_table[path] == (0, '-') for path in set(current_table) - set(old_table))


def check(name):
    if current_table[name][0] != 3:
        return corpus['observe'](compiler, name)
    result = subprocess.run([compiler, '--check', name], cwd=root, stdout=subprocess.DEVNULL,
                            stderr=subprocess.PIPE, timeout=60)
    first = re.search(rb'\[([A-Z0-9-]+)\]', result.stderr)
    return result.returncode, first[1].decode() if first else '-'


with output.open('w') as observed, ThreadPoolExecutor(max_workers=1) as worker:
    differences = []
    confirmed_original_cli = sorted(path for path in old_table if current_table[path] != old_table[path])
    assert len(confirmed_original_cli) == 7
    for name, actual in zip(names, worker.map(check, names), strict=True):
        print(name, *actual, sep='\t', file=observed)
        expected = old_table.get(name, current_table[name]) if current_table[name][0] == 3 else current_table[name]
        if actual != expected:
            differences.append((name, expected, actual))
    for name in confirmed_original_cli:
        assert current_table[name] == (3, 'P3-UNKNOWN-CALLEE') and old_table[name] == (0, '-')
        print(f'Established library CHECK-only contrast: {name} {old_table[name]}')

for name, expected, actual in differences:
    print(f'{name}: expected {expected}, observed {actual}')
print(f'{len(names) - len(differences)}/{len(names)} tracked baselines match')
print(f'CHECK-only expected refusal rows: {sum(current_table[name][0] == 3 for name in names)}')
print(f'Ordinary CLI rows: {sum(current_table[name][0] != 3 for name in names)}')
print('New positive rows:', ', '.join(sorted(set(current_table) - set(old_table))))
raise SystemExit(bool(differences))
