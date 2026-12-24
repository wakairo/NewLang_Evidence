from collections import Counter
from pathlib import Path
import csv
import json
import re

root = Path('/workspace/scratch/cycle7-p-evidence')
logs = root / 'fallback-comparison'
reference = root / 'integrated-return-loop'
raw = (logs / 'full-ctest.log').read_text()
rows = {}
for line_number, line in enumerate(raw.splitlines(), 1):
    match = re.match(r'\s*\d+/1710 Test\s+#\s*(\d+):\s+(\S+)\s+\.+\s*(Passed|\*\*\*\S+)', line)
    if match:
        number, name, outcome = match.groups()
        number = int(number)
        assert number not in rows, line
        rows[number] = name, outcome, line_number
with (reference / 'full-combined.tsv').open() as stream:
    prior = {int(row['index']): row for row in csv.DictReader(stream, delimiter='\t')}
assert len(prior) == len(rows) == 1710 and prior.keys() == rows.keys()
for number, (name, _, _) in rows.items():
    assert name == prior[number]['name'] and prior[number]['verified'] == 'Passed'
assert Counter(outcome for _, outcome, _ in rows.values()) == {'Passed': 1680, '***Failed': 30}
assert '2250.17 sec' in raw

annotations = {
    387: ('generated format or observer', 'Five-root source control emits C17 with a different preamble.'),
    388: ('generated format or observer', 'Five-root native driver expects five literal malloc(56) sites in generated C.'),
    391: ('generated format or observer', 'Five-root source test fails at the retained C17 preamble.'),
    392: ('generated format or observer', 'The captured-root driver requires five literal malloc(56) sites before native execution.'),
    396: ('generated format or observer', 'The retained live-tail driver requires the old five-site malloc(56) representation.'),
    398: ('C17 stop', 'The original shared-tail writer stops at emission with exit 4.'),
    418: ('C17 stop', 'The ordinary true-arm source stops at emission with V1-BACKEND-UNSUPPORTED.'),
    573: ('C17 stop', 'three_originals.nl stops at emission with exit 4.'),
    610: ('independent control', 'The regular pair observations pass. The separately frozen node_initial_some control stops at C17 with exit 4.'),
    614: ('independent control', 'The regular Copy IF observations pass. The separately frozen node_initial_some control stops at C17 with exit 4.'),
    645: ('C17 stop', 'The positive node_initial_some source stops at emission with exit 4 before the named-output oracle.'),
    800: ('C17 stop', 'The preceding CHECK assertion passes. Ordinary C17 fails for node_join_same_locator, the first input in the driver.'),
    1224: ('C17 stop', 'The canonical heap/lexical link source stops at C17 with exit 4.'),
    1229: ('C17 stop', 'Canonical heap_link_semantic CHECK and owned probe precede the failing C17 assertion. The identical tracked input exits 4.'),
    1230: ('generated format or observer', 'The emitted C does not carry the old NL_HEAP_RELOAN/carrier spelling checked before runtime.'),
    1233: ('generated format or observer', 'Emitted C has another receiver and allocator representation. The old observer harness stops before runtime.'),
    1253: ('C17 stop', 'The positive N2-raw-true owner-choice source stops at emission.'),
    1497: ('generated format or observer', 'Positive source emits C, but the old static nl_owner_ receiver declaration is absent.'),
    1500: ('generated format or observer', 'The two-heap observer expects the old literal malloc and free spellings before native execution.'),
    1516: ('generated format or observer', 'The five-root canonical output succeeds with exit 0 and lacks the expected retained classification.'),
    1518: ('generated format or observer', 'The five-root native harness stops at the allocator and assignment spellings in emitted C.'),
    1525: ('C17 stop', 'The positive Some composition stops at emission with exit 4.'),
    1526: ('C17 stop', 'The node_link_semantic control passes CHECK and public evidence. Its first barrier is BACKEND; the tracked input exits 4.'),
    1527: ('C17 stop', 'The asymmetric input used by the postjoin driver stops at C17 with exit 4.'),
    1530: ('C17 stop', 'node_initial_some passes CHECK and stops at the emission-success assertion. The tracked input exits 4.'),
    1533: ('C17 stop', 'The initial node_join_same_locator native input stops at C17. The identical tracked input exits 4.'),
    1557: ('C17 stop', 'node_two_normal_join stops at emission with exit 4.'),
    1565: ('C17 stop', 'The primary topology input produces exit 4 on both emission retries.'),
    1566: ('C17 stop', 'The positive two-roots source/evidence input produces exit 4 on both emission retries.'),
    1595: ('independent control', 'The Node target-model input p471/asymmetric.nl passes CHECK. Its before-GCC-guard driver exits 4 at C17 before testing host target guards.'),
}
assert set(annotations) == {number for number, (_, status, _) in rows.items() if status == '***Failed'}
cols = ('registration', 'reference_full', 'reference_isolated', 'reference_verified', 'comparison',
        'difference', 'observed_barrier', 'comparison_log_line', 'observation')
with (logs / 'registrations.tsv').open('w') as table, (logs / 'registration-differences.tsv').open('w') as diff:
    writers = [csv.writer(out, delimiter='\t', lineterminator='\n') for out in (table, diff)]
    for writer in writers:
        writer.writerow(('index', *cols))
    for number in sorted(rows):
        name, outcome, line = rows[number]
        old = prior[number]
        notes = annotations.get(number)
        if notes:
            category, observation = notes
            barrier = 'C17 exit 4' if category != 'generated format or observer' else 'old generated-output contract after C17 success'
        else:
            category = barrier = observation = '-'
        record = (number, name, old['full_ctest'], old['isolated_repeat'], old['verified'], outcome,
                  category, barrier, line, observation)
        writers[0].writerow(record)
        if notes:
            writers[1].writerow(record)

with (logs / 'tracked-pairs.tsv').open() as stream:
    inputs = list(csv.DictReader(stream, delimiter='\t'))
assert len(inputs) == 2399
lost = [row for row in inputs if row['reference_c17_rc'] == '0' and row['comparison_c17_rc'] != '0']
changed = [row for row in inputs if row['reference_c17_rc'] == row['comparison_c17_rc'] == '0'
           and row['reference_c17_sha256'] != row['comparison_c17_sha256']]
assert len(lost) == 35 and len(changed) == 12
assert all(row['comparison_c17_rc'] == '4' and row['comparison_c17_diag'] == 'V1-BACKEND-UNSUPPORTED' for row in lost)
assert all(row['reference_check_rc'] == row['comparison_check_rc'] and
           row['reference_check_diag'] == row['comparison_check_diag'] for row in inputs)
assert not any(row['reference_c17_rc'] != '0' and row['comparison_c17_rc'] == '0' for row in inputs)
with (logs / 'changed-native.tsv').open() as stream:
    pairs = list(csv.DictReader(stream, delimiter='\t'))
assert len(pairs) == 216 and {row['input'] for row in pairs} == {row['source'] for row in changed}
assert len({tuple(row[k] for k in ('input', 'host', 'opt', 'failure')) for row in pairs}) == 216
for row in pairs:
    releases = Counter(re.findall(r'\bF(\d+)\b', row['stdout']))
    grants = Counter(re.findall(r'\bA(\d+)\b', row['stdout']))
    assert releases == grants, row

categories = Counter(category for category, _ in annotations.values())
summary = {
    'reference_commit': '9a483d431f39f4a5675724f19b1f47f875be832e',
    'comparison_commit': 'be7bfd6de50f42b5490d6034b607d7ad92fff74a',
    'registered': 1710,
    'reference_verified_passed': 1710,
    'reference_restart_passed': 1709,
    'reference_isolated_repeat_passed': 1,
    'reference_restart_seconds': 2235.84,
    'comparison_passed': 1680,
    'comparison_failed': 30,
    'comparison_seconds': 2250.17,
    'failed_registration_classes': dict(categories),
    'failed_registrations_stopping_at_C17': categories['C17 stop'] + categories['independent control'],
    'failed_registrations_first_barrier_in_native_value_or_release': 0,
    'tracked_inputs': len(inputs),
    'tracked_CHECK_changes': 0,
    'tracked_new_C17_successes': 0,
    'tracked_lost_C17_successes': len(lost),
    'tracked_changed_C17s_retaining_success': len(changed),
    'changed_C17_paired_native_scenarios_matching_stdout_and_release': len(pairs),
    'actual_changed_C17_native_executions_in_pairs': len(pairs) * 2,
}
(logs / 'registration-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
