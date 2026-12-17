import hashlib
import json
from pathlib import Path
import re
import subprocess


root = Path('raw')
base = '6de0b3990f18d2e09b18b88e9333f69d96ee4186'
head, tree, parent = (root / 'final-qualified-pin.txt').read_text().split()
assert subprocess.check_output(['git', '-C', 'source', 'show', '-s',
                                '--format=%H %T %P'], text=True).split() == [head, tree, parent]
assert not subprocess.check_output(['git', '-C', 'source', 'status', '--porcelain=v1'])
paths = subprocess.check_output(['git', '-C', 'source', 'diff', '--name-only',
                                 base, head], text=True).splitlines()
assert paths == (root / 'final-paths.txt').read_text().splitlines()
diff = subprocess.check_output(['git', '-C', 'source', 'diff', '--full-index', '--binary',
                                base, head])
assert diff == (root / 'final-full-index.diff').read_bytes()
subprocess.run(['git', '-C', 'source', 'diff', '--check', base, head], check=True)

mode_reports = {}
reference = None
for mode in ('normal', 'address', 'undefined'):
    prefix = root / f'{mode}-qualification'
    assert (root / f'{mode}-qualification.status').read_text().strip() == '0'
    assert (prefix / 'status.txt').read_text().strip() == '1560/1560 pass'
    assert (prefix / 'pin.txt').read_text().split() == [head, tree, parent]
    inventory = json.loads((prefix / 'inventory.json').read_text())
    names = [test['name'] for test in inventory['tests']]
    if reference is None:
        reference = names
    assert names == reference and len(set(names)) == 1560
    output = (prefix / 'ctest.log').read_text(errors='replace')
    passed = re.findall(r'\bTest\s+#\d+:\s+(\S+)\s+\.+\s+Passed\b', output)
    recovery = prefix / 'recovery.log'
    retried = 0
    if recovery.exists():
        assert (prefix / 'first-status.txt').read_text().strip() == '8'
        assert (prefix / 'recovery-status.txt').read_text().strip() == '0'
        extra = recovery.read_text(errors='replace')
        passed += re.findall(r'\bTest\s+#\d+:\s+(\S+)\s+\.+\s+Passed\b', extra)
        retried = len((prefix / 'recovery-tests.txt').read_text().splitlines())
        assert f'100% tests passed, 0 tests failed out of {retried}' in extra
        output += '\n' + extra
    else:
        assert '100% tests passed, 0 tests failed out of 1560' in output
    assert sorted(passed) == sorted(names)
    assert sum(name.startswith('p2311_') for name in passed) == 5
    duration = re.findall(r'^Total Test time \(real\) =\s*([\d.]+) sec', output,
                          flags=re.MULTILINE)
    assert len(duration) == (2 if retried else 1)
    compiler = Path('qualified-tools') / f'newlangc-{mode}'
    with compiler.open('rb') as stream:
        binary = hashlib.file_digest(stream, 'sha256').hexdigest()
    assert binary == (prefix / 'newlangc.sha256').read_text().strip()
    mode_reports[mode] = {'passed': len(passed), 'retried': retried,
                          'seconds': sum(map(float, duration)),
                          'newlangc_sha256': binary}

standard = (root / 'standard-oracle-binaries.sha256').read_text().splitlines()[0]
assert standard.split()[0] == mode_reports['normal']['newlangc_sha256']
original = sorted(Path('originals').glob('*/*.nl'))
fixture_root = Path('source/tests/p2311')
assert len(original) == 9
for path in original:
    assert path.read_bytes() == (fixture_root / path.relative_to('originals')).read_bytes()
record = json.loads((root / 'standard-oracles-gcc/results.json').read_text())
assert record == json.loads((root / 'standard-oracles-clang-23/results.json').read_text())
original_rows = [entry for entry in record if entry['case'].startswith('originals/')]
assert len(original_rows) == 12
assert {entry['case'] for entry in original_rows} == {str(path) for path in original}
for entry in original_rows:
    path = Path(entry['case'])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == entry['sha256']
    assert not entry['named_stdout_bytes']
    if path.name.startswith(('03-', 'r04_', 'r05_')):
        assert entry['check'] == entry['emit'] == entry['named'] == 3
        assert not entry['bytes'] and entry['retained_on_failure']
    else:
        assert entry['check'] == entry['owned'] == entry['emit'] == entry['named'] == 0
        expected = -6 if path.name.startswith('04-') else 0
        assert entry['native_O0_O2'] == [[0, expected], [0, expected]]

frozen = Path('source/tests/p596/historical-hashes.json')
frozen_files = json.loads(frozen.read_text())
assert len(frozen_files) == 44
for relative, digest in frozen_files.items():
    assert hashlib.sha256((Path('source') / relative).read_bytes()).hexdigest() == digest
receipt = {'base': base, 'head': head, 'tree': tree, 'parent': parent, 'paths': len(paths),
           'diff_bytes': len(diff), 'diff_sha256': hashlib.sha256(diff).hexdigest(),
           'local_ctest': mode_reports, 'frozen_p596_members': len(frozen_files),
           'originals': len(original), 'original_phase_observations': len(original_rows)}
(root / 'final-qualification.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
