from pathlib import Path
import json
import runpy
import subprocess

ABOUT = Path(__file__).resolve().parent
ROOT = ABOUT / 'neighbors'
ROOT.mkdir()
FIRST = ABOUT / 'first'
CANDIDATE = Path('../build/newlangc').resolve()
ORIGINAL = FIRST / 'newlangc-985e60d'
BASE = ABOUT.parent / 'first' / 'newlangc-f177cf5'
runner = runpy.run_path('tests/p2383/run.py')
observe = runner['observe']
scalar = (FIRST / 'source/scalar.nl').read_text()
closed = (FIRST / 'source/closed.nl').read_text()
wide = runner['wide_result'](True).replace('amount: actual,', 'amount: actual + u16(1),')
wide = wide.replace('assert(amount == u16(513));', 'assert(amount == u16(514));')

def result(expr):
    return scalar.replace('            actual@value\n', f'            {expr}\n')

choices = {
    'swapped-local': (result('let saved = actual@value;\n            let delta = u8(1);\n            delta + saved'), 42, 'uint8_t', 41),
    'sub': (result('actual@value - u8(1)'), 40, 'uint8_t', 41),
    'mul': (result('actual@value * u8(3)'), 123, 'uint8_t', 41),
    'nested-selection': (result('if (actual@value == u8(41)) { if (false) { u8(239) } else { actual@value + u8(1) } } else { u8(223) }'), 42, 'uint8_t', 41),
    'sum-u16-payload': (wide.replace('initialize(cell, input,', 'initialize(cell, u16(513),'),
                        153, 'uint16_t', 513),
    'sum-u16-guarded': (wide.replace('            Reply::Found', '            assert(actual < u16(65535));\n            Reply::Found'),
                        153, 'uint16_t', 513),
    'store': ((FIRST / 'source/store.nl').read_text(), 42, 'uint8_t', 42),
    'third-tag': ((FIRST / 'source/third_tag.nl').read_text(), 41, 'uint8_t', 41),
}
records = {}
for name, (source, expected, typ, stored) in choices.items():
    path = ROOT / (name + '.nl')
    path.write_text(source)
    def precheck(cc, phases):
        return {p: subprocess.run([cc, *flags, path], capture_output=True)
                for p, flags in phases.items()}
    phases = {'check': ['--check'], 'emit': []}
    states = precheck(ORIGINAL, phases), precheck(CANDIDATE, phases)
    for ver, by_phase in zip(('v1', 'candidate'), states):
        for phase, process in by_phase.items():
            (ROOT / f'{name}.{ver}.{phase}.stdout').write_bytes(process.stdout)
            (ROOT / f'{name}.{ver}.{phase}.stderr').write_bytes(process.stderr)
    records[name] = [[p.returncode for p in s.values()] for s in states]
    if name in ('store', 'third-tag'):
        assert records[name] == [[0, 0], [0, 0]]
        assert states[0]['emit'].stdout == states[1]['emit'].stdout
    else:
        assert records[name] == [[0, 4], [0, 0]]
    for fail in (False, True):
        observe(CANDIDATE, '/usr/bin/gcc', 'none', ROOT, source,
                name + ('-fail' if fail else '-success'), 0 if fail else expected,
                typ, stored, fail)
    for executable in ROOT.glob(f'{name}-*/native'):
        executable.unlink()
    print(f'{name} CHECK/emit {records[name]}', flush=True)

children = {'bool': (FIRST / 'source/bool.nl').read_text(),
            'division-boundary': result('actual@value / u8(2)'), 'u16-unbounded': wide}
for name, source in children.items():
    path = ROOT / (name + '.nl')
    path.write_text(source)
    modes = [('base', BASE), ('v1', ORIGINAL), ('candidate', CANDIDATE)]
    states = []
    output = ROOT / (name + '.old.c')
    output.write_bytes(b'prior contents\n')
    prior = output.stat()
    for ver, compiler in modes:
        if name == 'division-boundary' and ver == 'base':
            continue
        rc = []
        for phase, flags in [('check', ['--check']), ('emit', []), ('named', ['--emit-c17-to', output])]:
            process = subprocess.run([compiler, '--contracts=check', *flags, path], capture_output=True)
            (ROOT / f'{name}.{ver}.{phase}.stdout').write_bytes(process.stdout)
            (ROOT / f'{name}.{ver}.{phase}.stderr').write_bytes(process.stderr)
            rc.append(process.returncode)
            assert not process.stdout
            assert output.read_bytes() == b'prior contents\n'
            now = output.stat()
            assert (prior.st_ino, prior.st_mtime_ns) == (now.st_ino, now.st_mtime_ns)
        states.append(rc)
    assert states == ([[3, 3, 3]] * len(states) if name != 'division-boundary' else [[0, 4, 4]] * 2)
    if name == 'bool':
        for ver in ('v1', 'candidate'):
            assert (ROOT / f'{name}.{ver}.check.stderr').read_bytes() == (ROOT / f'{name}.base.check.stderr').read_bytes()
    if name == 'u16-unbounded':
        original = (ROOT / f'{name}.v1.check.stderr').read_bytes()
        assert b'[INTEGER-ARITHMETIC-PRECISION]' in original
        assert (ROOT / f'{name}.candidate.check.stderr').read_bytes() == original
    records[name] = states
    print(f'{name} CHECK/stdout/named {states}, zero stdout and preserved output', flush=True)
(ROOT / 'results.json').write_text(json.dumps(records, indent=2) + '\n')
