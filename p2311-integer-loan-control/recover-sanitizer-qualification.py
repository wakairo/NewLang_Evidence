import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


mode, = sys.argv[1:]
assert mode in ('address', 'undefined')
build = Path(f'{mode}-build')
raw = Path('raw') / f'{mode}-qualification'
status_file = raw.with_suffix('.status')
assert status_file.read_text().strip() == '8'
assert not (raw / 'recovery-status.txt').exists()
pin = Path('raw/final-qualified-pin.txt').read_text()
assert (raw / 'pin.txt').read_text() == pin


def assert_pin():
    assert subprocess.check_output(['git', '-C', 'source', 'show', '-s',
                                    '--format=%H %T %P'], text=True) == pin
    assert not subprocess.check_output(['git', '-C', 'source', 'status', '--porcelain=v1'])
    with (build / 'newlangc').open('rb') as binary:
        digest = hashlib.file_digest(binary, 'sha256').hexdigest()
    assert digest == (raw / 'newlangc.sha256').read_text().strip()


assert_pin()
inventory = json.loads((raw / 'inventory.json').read_text())['tests']
names = {test['name'] for test in inventory}
log = (raw / 'ctest.log').read_text(errors='replace')
results = re.findall(r'^\s*\d+/1560 Test\s+#\d+:\s+(\S+)\s+\.+\s*(\S+)',
                     log, flags=re.MULTILINE)
assert len(results) == len(names) == 1560 and {name for name, _ in results} == names
failures = [name for name, result in results if result != 'Passed']
assert failures and all(result in ('Passed', '***Failed') for _, result in results)
assert f'{len(failures)} tests failed out of {len(names)}' in log
for name in failures:
    start = re.search(r'\bTest\s+#\d+:\s+' + re.escape(name) + r'\s+\.+\s*\*\*\*Failed[^\n]*\n',
                      log)
    assert start, name
    failure_body = re.split(r'\n\s+(?:Start\s+\d+:|\d+/1560 Test)', log[start.end():],
                            maxsplit=1)[0]
    assert 'No space left on device' in failure_body, name

out = raw / 'recovery-tests.txt'
out.write_text(''.join(name + '\n' for name in failures))
command = ['ctest', '--test-dir', str(build), '--tests-from-file', str(out.resolve())]
recovery_inventory = subprocess.check_output([*command, '--show-only=json-v1'])
(raw / 'recovery-inventory.json').write_bytes(recovery_inventory)
assert {test['name'] for test in json.loads(recovery_inventory)['tests']} == set(failures)

temp = Path('temp') / f'{mode}-recovery'
temp.mkdir()
env = {**os.environ, 'TMPDIR': str(temp.resolve()),
       'ASAN_OPTIONS': 'detect_leaks=1:halt_on_error=1',
       'UBSAN_OPTIONS': 'halt_on_error=1:print_stacktrace=1'}
command += ['--parallel', '1', '--output-on-failure']
(raw / 'recovery-command.json').write_text(json.dumps(command, indent=2) + '\n')
with (raw / 'recovery.log').open('wb') as stream:
    run = subprocess.run(command, env=env, stdout=stream, stderr=subprocess.STDOUT)
(raw / 'recovery-status.txt').write_text(f'{run.returncode}\n')
shutil.copyfile(build / 'Testing/Temporary/LastTest.log', raw / 'recovery-details.log')
if run.returncode:
    raise SystemExit(run.returncode)
assert_pin()
recovered = re.findall(r'\bTest\s+#\d+:\s+(\S+)\s+\.+\s+Passed\b',
                       (raw / 'recovery.log').read_text(errors='replace'))
assert sorted(recovered) == sorted(failures)
binary = Path('qualified-tools') / f'newlangc-{mode}'
shutil.copyfile(build / 'newlangc', binary)
binary.chmod(0o700)
with binary.open('rb') as stream:
    assert hashlib.file_digest(stream, 'sha256').hexdigest() == (raw / 'newlangc.sha256').read_text().strip()
(raw / 'first-status.txt').write_text(status_file.read_text())
(raw / 'status.txt').write_text('1560/1560 pass\n')
status_file.write_text('0\n')
print(f'{mode}: {len(names) - len(failures)} first-pass + {len(recovered)} retry-pass, exact pin', flush=True)
