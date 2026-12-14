from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import subprocess
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parent
qualified = root / 'qualified'
head, tree, *parents = (qualified / 'identity.txt').read_text().split()
base, base_tree, *base_parents = (root / 'baseline-identity.txt').read_text().split()
assert parents == [base]
assert subprocess.check_output(
    ['git', '-C', root / 'source', 'show', '-s', '--format=%H %T %P', 'HEAD'],
    text=True,
).split() == [head, tree, base]
diff = (qualified / 'candidate.diff').read_bytes()
diff_now = subprocess.check_output(
    ['git', '-C', root / 'source', 'diff', '--full-index', '--binary', base, head]
)
assert diff == diff_now
paths = subprocess.check_output(
    ['git', '-C', root / 'source', 'diff', '--name-only', base, head], text=True
).splitlines()


def result_set(name):
    cases = ET.parse(qualified / f'{name}.xml').findall('.//testcase')
    names = {case.attrib['name']: case for case in cases}
    assert len(names) == len(cases)
    return names


def summary(cases):
    return Counter(
        'failed' if case.find('failure') is not None or case.find('error') is not None
        else 'skipped' if case.find('skipped') is not None
        else 'passed'
        for case in cases.values()
    )


modes = {}
for mode in ('release', 'address', 'undefined'):
    assert (qualified / f'{mode}-head.txt').read_text().strip() == head
    assert (qualified / f'{mode}-driver-oom.status').read_text().strip() == '0'
    inventory = json.loads((qualified / f'{mode}-inventory.json').read_text())
    names = {case['name'] for case in inventory['tests']}
    initial = result_set(mode)
    assert initial.keys() == names
    final = initial.copy()
    status = int((qualified / f'{mode}-ctest.status').read_text())
    if mode == 'address':
        assert status == 8 and summary(initial) == {'passed': 64, 'failed': 1}
        retry = result_set('address-p2143-replay')
        assert retry.keys() == {'p2143_if_field.integration'}
        assert (qualified / 'address-p2143-replay.status').read_text().strip() == '0'
        final.update(retry)
    replays = []
    if mode == 'release' and status == 8:
        for name, case in initial.items():
            if case.find('failure') is None:
                continue
            assert case.find('failure').get('message') == 'Timeout', case.attrib
            normal = json.loads((qualified / 'release-replay-candidate' / name / 'result.json').read_text())
            before = json.loads((qualified / 'release-replay-base' / name / 'result.json').read_text())
            assert normal['exit'] == before['exit'] == 0
            assert (qualified / 'release-replay-candidate' / name / 'stdout').read_bytes() == (qualified / 'release-replay-base' / name / 'stdout').read_bytes()
            final[name] = ET.Element('testcase', name=name)
            replays.append(dict(name=name, initial_timeout_s=normal['initial_timeout_s'],
                                candidate_s=normal['wall_s'], base_s=before['wall_s']))
    elif mode != 'address':
        assert status == 0
    assert summary(final) == {'passed': len(names)}, (mode, summary(final))
    modes[mode] = dict(inventory=len(names), initial=dict(summary(initial)),
                       final=dict(summary(final)), driver_oom='passed', replays=replays)

assert (qualified / 'format-all.status').read_text().strip() == '0'
for compiler in ('gcc', 'clang'):
    assert len((qualified / f'native-{compiler}.log').read_text().splitlines()) == 11
report = dict(issue=2234, trial=19, head=head, tree=tree, parents=parents,
              base=base, base_tree=base_tree, base_parents=base_parents,
              changed_paths=paths, diff_bytes=len(diff), diff_sha256=sha256(diff).hexdigest(),
              tests=modes, formatter='passed', llvm_backend='not run locally',
              full_sanitizer_matrices='not run locally')
(qualified / 'qualification.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({**report, 'changed_paths': len(paths)}, indent=2))
