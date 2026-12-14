from hashlib import sha256
import json
from pathlib import Path
import subprocess
from xml.etree import ElementTree as ET


root = Path('evidence')
head, tree, parent = (root / 'public-identity.txt').read_text().split()
base = '4feaba766ad303ea649c80762b9de635cdcf6402'
assert subprocess.check_output(['git', '-C', 'final-source', 'rev-parse', 'HEAD'], text=True).strip() == head


def ctest(label):
    rows = list(ET.parse(root / (label + '.xml')).iter('testcase'))
    passed = [row.get('name') for row in rows if row.attrib.get('status') == 'run'
              and all(row.find(tag) is None for tag in ('failure', 'skipped', 'error'))]
    failed = [row.get('name') for row in rows if row.find('failure') is not None]
    assert len(rows) == len(passed) + len(failed), label
    return dict(log=label + '.log', junit=label + '.xml', total=len(rows), passed=len(passed),
                failed=failed, names=passed)


initial = ctest('initial-release')
selected = ctest('public-validation-release')
assert initial['total'] == 1509 and len(initial['failed']) == 36
assert selected['total'] == selected['passed'] == 152
assert set(initial['failed']) <= set(selected['names'])
sanitizers = {mode: ctest('public-' + mode + '-focus') for mode in ('address', 'undefined')}

for mode, result in sanitizers.items():
    assert (root / ('public-' + mode + '-head.txt')).read_text().split() == [head, tree, parent]
    assert result['passed'] == result['total'] == 2
    assert 'positions=488' in (root / ('public-' + mode + '-oom.log')).read_text()

native = {}
for host in ('gcc', 'clang'):
    rows = (root / ('public-native-' + host + '.log')).read_text().splitlines()
    positives = [row.split()[0] for row in rows if 'native values' in row]
    negatives = [row.split()[0] for row in rows if 'named output preserved' in row]
    assert len(positives) == 8 and len(negatives) == 15
    native[host] = dict(optimization=['-O0', '-O2'], positives=positives, negatives=negatives)
assert (root / 'public-formatter.status').read_text().strip() == '0'
assert 'positions=683' in (root / 'public-order-oom.log').read_text()
diff = (root / 'public-full-index.diff').read_bytes()
all_tests = {row['name'] for row in json.loads((root / 'final-ctest-inventory.json').read_bytes())['tests']}
assert len(all_tests) == 1509 and set(selected['names']) <= all_tests

result = dict(
    issue=2260, base=base, head=head, tree=tree, parent=parent, frontend_only=True,
    diff=dict(bytes=len(diff), sha256=sha256(diff).hexdigest(), paths=(root / 'public-paths.txt').read_text().splitlines()),
    author_stack=(root / 'public-commit-objects.txt').read_text().splitlines(),
    initial=dict(head='b8e446f8bb4d70e55ed23dfedc381067e2b44b8f', **initial),
    selected_release=selected, exact_head_local_release_not_run=sorted(all_tests - set(selected['names'])),
    compiler_sanitizers=sanitizers, host_native=native, normal_ordered_write_oom_positions=683,
    scalar_write_oom_positions_per_sanitizer=488,
    original_sources='candidate/r-public-qualification/results.json',
    format='clang-format 23.1.3',
    local_not_run=['full LLVM build', 'full sanitizer suites', 'non-native ABI'],
)
(root / 'qualified-tests.json').write_text(json.dumps(result, indent=2) + '\n')
print('Exact release', selected['passed'], 'Initial release failures preserved', len(initial['failed']),
      'Other release rows not rerun', len(result['exact_head_local_release_not_run']),
      'Native positive and negative per host', 8, 15)
