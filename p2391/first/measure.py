import json
from hashlib import sha256
from pathlib import Path
import re
import subprocess

root = Path(__file__).resolve().parent
public = Path('/workspace/scratch/p2391-v-fixtures.json')
body = json.loads(public.read_text())['body']
src_dir = root / "source"
src_dir.mkdir(exist_ok=True)
v_names = ['baseline.nl', 'maintained.nl', 'baseline.c', 'maintained.c', 'allocator_probe.c']
for name in v_names:
    code = re.search(r'<summary>' + re.escape(name) + r'</summary>\n\n```\w+\n(.*?)```', body, re.S)[1]
    digest = re.search(r'^([0-9a-f]{64})  ' + re.escape(name) + r'$', body, re.M)[1]
    assert sha256(code.encode()).hexdigest() == digest, name
    (src_dir / ("v-" + name)).write_text(code)
scalar, closed = (Path('tests/p2383') / 'one_scalar.nl').read_text(), (Path('tests/p2383') / 'one_closed_copy.nl').read_text()
tail = '            actual@value\n'
unit_entry = 'fn main() -> unit {\n    let observed = stage_contrast();\n    unit\n}\n'
assert unit_entry in scalar
param = scalar.replace('fn stage_contrast()', 'fn stage_contrast(input: u8)').replace('value: u8(41)', 'value: input').replace('stage_contrast();','stage_contrast(u8(41));')
once = param[:param.index('fn main()')]
pure = 'fn half(x: u8) -> u8 { x / u8(2) }\n\n'
variants = {
    'one-scalar': scalar,
    'one-closed': closed,
    'repeat': once + '''fn main() -> unit {
    let first = stage_contrast(u8(27));
    let second = stage_contrast(u8(41));
    assert(first == u8(27));
    assert(second == u8(41));
}
''',
    'wrapper': once + '''fn wrapper(x: u8) -> u8 { stage_contrast(x) }
fn main() -> unit {
    let observed = wrapper(u8(41));
    assert(observed == u8(41));
}
''',
    'division': scalar.replace(tail, '            actual@value / u8(2)\n'),
    'usize-conversion': scalar.replace(tail, '            u8(usize(40) + usize(2))\n'),
    'ordinary-call': pure + scalar.replace(tail, '            half(actual@value)\n'),
    'ordinary-match': 'sum Pick { Missing, Present(u8) }\n' + scalar.replace(tail, '            match Pick::Present(actual@value) { Missing => { u8(0) }, Present(v) => { v }, }\n'),
    'pure-composition': '''sum Pick { Missing, Present(u8) }
fn half(x: u8) -> u8 { x / u8(2) }
fn compute(x: u8) -> u8 {
    match Pick::Present(half(x)) {
        Missing => { u8(0) },
        Present(v) => { v + u8(usize(40) + usize(2)) },
    }
}
fn main() -> unit {
    let observed = compute(u8(40));
    assert(observed == u8(62));
}
''',
    'bool-grant': scalar.replace('fn stage_contrast() -> u8', 'fn stage_contrast() -> bool').replace('None => { u8(0) }', 'None => { false }').replace(tail, '            actual@value == u8(41)\n'),
    'bool-pure': '''fn stage_contrast(input: u8) -> bool { input == u8(41) }
fn main() -> unit {
    let observed = stage_contrast(u8(41));
    assert(observed);
}
''',
}
for name, value in variants.items():
    (src_dir / (name + '.nl')).write_text(value)
results = []
for path in sorted(src_dir.glob('*.nl')):
    directory = root / path.stem
    directory.mkdir(exist_ok=True)
    target = directory / 'output.c'
    prior = b'/* earlier named output */\n'
    target.write_bytes(prior)
    before = target.stat()
    result = {'case': path.stem, 'sha256': sha256(path.read_bytes()).hexdigest()}
    for phase, flags in [('check', ['--check']), ('named', ['--emit-c17-to', target]), ('stdout', [])]:
        p = subprocess.run([root / 'newlangc-13cc385', '--contracts=check', *flags, path], capture_output=True)
        (directory / (phase + '.out')).write_bytes(p.stdout)
        (directory / (phase + '.err')).write_bytes(p.stderr)
        result[phase] = [p.returncode, len(p.stdout), p.stderr.decode().splitlines()[:1]]
    after = target.stat()
    result['preserved'] = (target.read_bytes() == prior and (before.st_ino, before.st_mtime_ns) == (after.st_ino, after.st_mtime_ns))
    results.append(result)
    print(path.stem, *(result[k][:2] for k in ('check','named','stdout')), result['check'][2] or result['named'][2], result['preserved'], flush=True)
(root / 'results.json').write_text(json.dumps(results, indent=2) + '\n')

for name in ('baseline', 'maintained'):
    for opt in ('O0', 'O2'):
        out = root / f'v-{name}-{opt}'
        exe = out.with_suffix('.exe')
        cmd = ['/usr/bin/gcc', '-std=c17', '-pedantic-errors', '-Wall', '-Wextra', '-Werror', '-' + opt]
        if name == 'maintained':
            cmd += ['-DV2379_CHANGED']
        cmd += [src_dir / ('v-' + name + '.c'), src_dir / 'v-allocator_probe.c']
        cmd += ['-Wl,--wrap=' + x for x in ('main', 'malloc', 'aligned_alloc', 'free')]
        p = subprocess.run([*cmd, '-o', exe], capture_output=True)
        out.with_suffix('.build').write_bytes(p.stdout + p.stderr)
        if p.returncode == 0:
            p = subprocess.run([exe], capture_output=True)
            out.with_suffix('.oracle').write_bytes(p.stdout + p.stderr)
            exe.unlink()
        print(name, opt, 'V C oracle', p.returncode, flush=True)
