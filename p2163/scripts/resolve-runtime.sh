python3 -B - <<'PY'
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess

raw = Path('raw/full')
labels = {'before': '726e91348fde775694194b318a9013dd70071ec6',
          'after': '8effeb35f3c494497b2c5c17338b40de86054fbc'}
roots = set((raw / 'focused-targets.txt').read_text().splitlines())
result = {}
for side, pin in labels.items():
    def git_source(path):
        return subprocess.check_output(['git', '-C', 'source', 'show', f'{pin}:{path}'])
    rows = json.loads((raw / side / 'inventory.stdout').read_text())['tests']
    runner = next(row for row in rows if row['name'] == 'p633_local_cli.integration')
    caller_path = re.search(r'(tests/p\d+/[^/]+\.py)$', runner['command'][1])[1]
    caller = git_source(caller_path)
    package = re.search(rb"root\.parent / '([^']+)'\)\)", caller)[1].decode()
    module = re.search(rb"from (\w+) import exercise", caller)[1].decode()
    helper_path = f'tests/{package}/{module}.py'
    helper = git_source(helper_path)
    targets = sorted({node.right.value for node in ast.walk(ast.parse(helper))
                      if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div)
                      and isinstance(node.left, ast.Attribute)
                      and node.left.attr == 'parent'
                      and isinstance(node.right, ast.Constant)
                      and isinstance(node.right.value, str)
                      and node.right.value.endswith(('_probe', '_test'))})
    cmake = raw / side / 'codemodel'
    configured = json.loads(next(cmake.glob('codemodel-v2-*.json')).read_text())
    names = {row['name'] for row in configured['configurations'][0]['targets']}
    assert targets and set(targets) <= names
    roots.update(targets)
    result[side] = {'caller': caller_path, 'caller_sha256': hashlib.sha256(caller).hexdigest(),
                    'import': helper_path, 'import_sha256': hashlib.sha256(helper).hexdigest(),
                    'built_targets': targets}
assert result['before'] == result['after']
(raw / 'runtime-companions.json').write_text(json.dumps(result, indent=2) + '\n')
(raw / 'focused-targets-qualified.txt').write_text('\n'.join(sorted(roots)) + '\n')
print(result['after'])
print(len(roots), 'build roots for the same 41 CTests')
PY
