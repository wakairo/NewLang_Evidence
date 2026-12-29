"""Compare the three public-source runs. Use the directory containing the reports."""
import gzip
import json
from collections import Counter
from pathlib import Path
import sys


keys = ('base', 'heap', 'candidate')
directory = Path(sys.argv[1])
variants = {key: {} for key in keys}
for table in ('heap-summary-pair.jsonl.gz', 'owner-sum-summary.jsonl.gz'):
    with gzip.open(directory / table, 'rt') as stream:
        for line in stream:
            row = json.loads(line)
            variants[row['variant']][row['blob']] = row

baseline = variants['base']
assert all(len(rows) == 550 and rows.keys() == baseline.keys() for rows in variants.values())
counts = (
    'variant\tinputs\tordinary_pass\tordinary_reject\tall_bodyless\t'
    'call_bearing_observations\tneeds_body_observations\tunique_needs_body_definitions\n'
)
for key, rows in variants.items():
    exits = Counter(row['exit'] for row in rows.values())
    accepted = [row for row in rows.values() if row['exit'] == 0]
    phases = Counter(phase for row in accepted for _, phase, _ in row['definitions'])
    all_bodyless = sum(all(phase != 'needs-body' for _, phase, _ in row['definitions'])
                       for row in accepted)
    unique_needs = sum(len({name for name, phase, _ in row['definitions']
                            if phase == 'needs-body'}) for row in accepted)
    calls = phases['told'] + phases['needs-body']
    counts += (f'{key}\t{len(rows)}\t{exits[0]}\t{exits[3]}\t{all_bodyless}\t{calls}\t'
               f'{phases["needs-body"]}\t{unique_needs}\n')
(directory / 'counts.tsv').write_text(counts)

changes = 'subject\tblob\tdefinition\tbase_phase\tcandidate_phase\tbase_code\tcandidate_code\n'
for blob, row in sorted(baseline.items(), key=lambda item: item[1]['subject']):
    heap_trial, candidate = variants['heap'][blob], variants['candidate'][blob]
    assert ((row['exit'], row['diagnostic']) ==
            (heap_trial['exit'], heap_trial['diagnostic']) ==
            (candidate['exit'], candidate['diagnostic']))
    earlier = {tuple(entry) for entry in row['definitions']}
    later = {tuple(entry) for entry in candidate['definitions']}
    for name, phase, code in sorted(earlier - later):
        [matching] = sorted(entry for entry in later - earlier if entry[0] == name)
        changes += '\t'.join((row['subject'], blob, name, phase, matching[1], code,
                              matching[2])) + '\n'
(directory / 'changed-definitions.tsv').write_text(changes)
