"""Verify and index the complete fixed GCC Debug CTest results."""

from csv import writer
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


records = Path(sys.argv[1]).resolve()
raw_path = records / 'full-ctest-resumed.log'
raw = raw_path.read_text()
manifest = records / 'test-list-resumed.json'
if manifest.is_file():
    registration_json = manifest.read_bytes()
else:
    registration_json = gzip.decompress(manifest.with_suffix('.json.gz').read_bytes())
registrations = json.loads(registration_json)['tests']
assert len(registrations) == 1710
pattern = re.compile(r'^\s*(\d+)/(\d+) Test\s+#\s*(\d+):\s+(\S+)\s+\.+\s+(\S+)\s+([0-9.]+) sec$')
rows = {}
for log_line, line in enumerate(raw.splitlines(), 1):
    match = pattern.match(line)
    if match is None:
        continue
    completed, total, number, name, result, seconds = match.groups()
    index = int(number)
    assert int(total) == len(registrations) and index not in rows, line
    assert name == registrations[index - 1]['name'], line
    rows[index] = name, result, seconds, int(completed), log_line

assert set(rows) == set(range(1, len(registrations) + 1))
assert {row[3] for row in rows.values()} == set(rows)
assert all(row[1] == 'Passed' for row in rows.values())
wall = re.search(r'^Total Test time \(real\) =\s+([0-9.]+) sec$', raw, re.MULTILINE)
assert wall and '100% tests passed, 0 tests failed out of 1710' in raw
with (records / 'full-registration-results.tsv').open('w') as stream:
    table = writer(stream, delimiter='\t', lineterminator='\n')
    table.writerow(('index', 'registration', 'result', 'seconds', 'completion_order', 'raw_log_line'))
    for index in sorted(rows):
        table.writerow((index, *rows[index]))
print(f'{len(rows)}/{len(rows)} CTest registrations passed in {wall[1]} s')
for index, (name, result, seconds, _, line) in rows.items():
    if name in ('p1227_oom.unit', 'p2468_affine_sums.integration', 'llvm.c_api') or name.startswith('t991_'):
        print(f'{index} {name} {result} {seconds} s (raw line {line})')
print(f'SHA-256 {sha256(raw_path.read_bytes()).hexdigest()} {raw_path.name}')
