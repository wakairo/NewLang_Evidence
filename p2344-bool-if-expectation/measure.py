import hashlib
import json
from pathlib import Path
import re
import resource
import runpy
import subprocess
import sys

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
raw = Path(__file__).resolve().parent
repo, compiler, clang, destination = (Path(arg).resolve() for arg in sys.argv[1:])
destination.mkdir()
source_unit = (raw / 'if-test-old.c').read_bytes()
match = re.search(rb'test_rejected\(f.context, "(if\(true\)\{unit\}else\{unit\})", TEST_SOURCE,', source_unit)
assert match
expression = match[1]
(raw / 'p13-original.fragment').write_bytes(expression)


def unit(text):
    return b'fn main() -> unit { ' + text + b' }\n'


p2007 = runpy.run_path(str(repo / 'tests/p2007/fixtures.py'))
p2007_cases = {name: (text, verdict) for name, text, verdict in p2007['refused']()}
p2007_source, p2007_verdict = p2007_cases['branch-from-literal-bool']
rows = {}
cases = {
    'p13-exact': (unit(expression), None),
    'p13-false-sibling': (unit(expression.replace(b'true', b'false')), None),
    'literal-arm-values': (unit(b'let a = if (true) { u8(19) } else { u8(43) }; '
                               b'let b = if (false) { u8(61) } else { u8(97) }; '
                               b'assert(a == u8(19)); assert(b == u8(97)); unit'), None),
    'nonbool-u8': (unit(expression.replace(b'true', b'u8(1)')), 'P13-IF-CONDITION'),
    'nonbool-unit': (unit(expression.replace(b'true', b'unit')), 'P13-IF-CONDITION'),
    'capital-unbound': (unit(expression.replace(b'true', b'True')), 'P3-UNKNOWN-BINDING'),
    'unknown-arm': (unit(expression.replace(b'else{unit}', b'else{missing}')), 'P3-UNKNOWN-BINDING'),
    'p2331-original': ((repo / 'tests/p2331/proposal-bool.nl').read_bytes(), None),
    'p2007-literal-branch': (p2007_source.encode(), p2007_verdict[2]),
}


def stat(file):
    s = file.stat()
    return file.read_bytes(), s.st_ino, s.st_mtime_ns, s.st_ctime_ns


def run(prefix, path, *args):
    result = subprocess.run(args, capture_output=True, timeout=90)
    (path / (prefix + '.stdout')).write_bytes(result.stdout)
    (path / (prefix + '.stderr')).write_bytes(result.stderr)
    return {'status': result.returncode, 'stdout_bytes': len(result.stdout),
            'diagnostics': re.findall(r'\[([^\]\n]+)\]', result.stderr.decode())}


for name, (data, expected_code) in cases.items():
    case = destination / name
    case.mkdir()
    source = case / 'input.nl'
    source.write_bytes(data)
    old, absent = case / 'prior.c', case / 'absent.c'
    old.write_bytes(b'/* previous complete C17 */\n')
    before = stat(old)
    row = rows[name] = {'expected_diagnostic': expected_code,
                        'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    row['check'] = run('check', case, compiler, '--check', source)
    row['c17'] = run('c17', case, compiler, source)
    row['named'] = run('named', case, compiler, '--emit-c17-to', old, source)
    row['absent'] = run('absent', case, compiler, '--emit-c17-to', absent, source)
    if row['c17']['status'] == 0:
        row['outputs_match'] = old.read_bytes() == (case / 'c17.stdout').read_bytes() == absent.read_bytes()
        assert row['outputs_match']
        native = case / 'native'
        for opt in ('-O0', '-O2'):
            compile = run('compile' + opt, case, clang, '-std=c17', '-pedantic-errors', '-Wall', '-Wextra', '-Werror', opt, old, '-o', native)
            assert not compile['status'], (name, opt, compile)
            result = run('native' + opt, case, native)
            row['native' + opt] = result
            native.unlink()
    else:
        row['outputs_preserved'] = before == stat(old) and not absent.exists() and not list(case.glob('*.tmp.*'))
        assert row['outputs_preserved'] and not row['c17']['stdout_bytes']
    print(name, row['check'], row['c17'], flush=True)
(destination / 'results.json').write_text(json.dumps(rows, indent=2) + '\n')
