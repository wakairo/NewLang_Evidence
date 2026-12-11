"""Repeat one already registered CTest command in a separate process."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

inventory, test_name, evidence_dir = sys.argv[1:]
record = next(test for test in json.loads(Path(inventory).read_text())['tests']
              if test['name'] == test_name)
properties = {item['name']: item['value'] for item in record['properties']}
command = record['command']
cwd = properties['WORKING_DIRECTORY']
env = os.environ.copy()
for setting in properties.get('ENVIRONMENT', []):
    key, value = setting.split('=', 1)
    env[key] = value
root = Path(evidence_dir)
root.mkdir(parents=True, exist_ok=True)
ledger = {'name': test_name, 'command': command, 'cwd': cwd,
          'timeout': properties['TIMEOUT'], 'test_environment': properties.get('ENVIRONMENT', [])}
start = time.monotonic()
with (root / 'stdout').open('wb') as stdout, (root / 'stderr').open('wb') as stderr:
    try:
        result = subprocess.run(command, cwd=cwd, env=env, stdout=stdout, stderr=stderr,
                                timeout=properties['TIMEOUT'])
        ledger['status'] = result.returncode
    except subprocess.TimeoutExpired:
        ledger['status'] = 124
ledger['seconds'] = round(time.monotonic() - start, 3)
(root / 'receipt.json').write_text(json.dumps(ledger, indent=2) + '\n')
print(json.dumps(ledger))
sys.exit(ledger['status'])
