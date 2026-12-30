"""Compare the candidate's normal and read-only instrumented runs."""
from collections import Counter
import csv
from pathlib import Path
import re
import subprocess
import sys

head, observer, groups, public, out = (Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
cases = sorted((groups / 'inputs').glob('*.nl'))
for name in ('h07', 'h07-rejected-tag', 'h09-distinct-left', 'h09-distinct-right',
             'a10', 'A2', 'B4', 'F-taken-conditional-trial'):
    cases.append(public / 'inputs' / (name + '.nl'))

def run(compiler, kind, case, entrance):
    target = out / f'{case.stem}-{entrance}-{kind}'
    target.mkdir()
    output = target / 'unit.c'
    output.write_bytes(b'F unchanged\n')
    options = ['--check'] if entrance == 'check' else ['--emit-c17-to', output]
    result = subprocess.run([compiler, *options, case], capture_output=True, timeout=60)
    (target / 'stderr').write_bytes(result.stderr)
    (target / 'stdout').write_bytes(result.stdout)
    lines = result.stderr.splitlines(keepends=True)
    diagnostics = b''.join(line for line in lines if not line.startswith(b'F30 '))
    events = tuple(line.decode().strip() for line in lines if line.startswith(b'F30 '))
    return (result.returncode, result.stdout, diagnostics, output.read_bytes()), events

counts = Counter()
with (out / 'observed.tsv').open('w') as file:
    records = csv.writer(file, delimiter='\t', lineterminator='\n')
    records.writerow(('case', 'entry', 'exit', 'note', 'skip', 'actual', 'body',
                      'world', 'mixed_actual', 'generated_same'))
    for case in cases:
        for entrance in ('check', 'emit'):
            ordinary, plain_events = run(head, 'plain', case, entrance)
            instrumented, events = run(observer, 'observed', case, entrance)
            assert ordinary == instrumented and not plain_events, (case, entrance)
            prefix = Counter(event.split()[1] for event in events)
            assert prefix['note_if'] == prefix['selected']
            assert prefix['prior_check'] <= 2 * prefix['note_if']
            actuals = [event for event in events if event.startswith('F30 actual_result definition=0 ')]
            bodies = [event for event in events if event.startswith('F30 body_commit ') and event.endswith(' definition=0')]
            assert len(actuals) == len(bodies), (case, entrance, actuals, bodies)
            assert all(re.search(r'actual=(\d+) selected=\1 ', event)
                       for event in actuals), (case, entrance)
            assert [line.split('actual=')[-1].split()[0] for line in actuals] == [
                line.split('actual=')[-1].split()[0] for line in bodies], (case, entrance)
            world = events.count('F30 entry_evidence value=3')
            mixed = [event for event in events if 'returning=1' in event and
                     'representative=0' not in event and
                     not re.search(r'actual=(\d+) representative=\1 ', event)]
            records.writerow((case.stem, entrance, ordinary[0], prefix['note_if'],
                              prefix['prior_check'], len(actuals), len(bodies), world,
                              len(mixed), True))
            counts.update({'rows': 1, 'note': prefix['note_if'], 'skip': prefix['prior_check'],
                           'actual': len(actuals), 'body': len(bodies), 'world': world,
                           'mixed': len(mixed)})
assert all(counts[key] > 0 for key in ('note', 'skip', 'actual', 'body', 'world', 'mixed')), counts
print(dict(counts))
