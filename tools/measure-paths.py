"""Read staged plans and run the public P rejection control in a test-only copy."""
from hashlib import sha256
from pathlib import Path
import os
import re
import subprocess
import sys

root, inputs, out = (Path(a).resolve() for a in sys.argv[1:])
out.mkdir()
plain = root / 'build-head' / 'newlangc'
observer = root / 'build-observed' / 'newlangc'
sentinel = b'previous named C17 destination\n'

def run(compiler, source, path, attempt, name, observe=False, change=False):
    env = dict(os.environ, LC_ALL='C')
    env.pop('P2655_C17_PATH_DIR', None)
    env.pop('P2655_MUTATE_SEALED', None)
    if observe:
        env['P2655_C17_PATH_DIR'] = str(attempt)
    if change:
        env['P2655_MUTATE_SEALED'] = '1'
    p = subprocess.run([compiler, '--emit-c17-to', path, source], env=env,
                       capture_output=True, timeout=60)
    (attempt / (name + '.stderr')).write_bytes(p.stderr)
    (attempt / (name + '.stdout')).write_bytes(p.stdout)
    return p

print('case\tcheck_status\tstaged\tbyte_equal\tpublic_equal\tsha256')
for case in ('both-paths', 'denied-payload-one', 'different-c17', 'different-c17-p'):
    source = inputs / (case + '.nl')
    dst = out / case
    dst.mkdir()
    unobserved_file, observed_file = dst / 'plain.c', dst / 'observed.c'
    ordinary = run(plain, source, unobserved_file, dst, 'plain')
    read = run(observer, source, observed_file, dst, 'observed', observe=True)
    assert not ordinary.returncode and not read.returncode and ordinary.stdout == read.stdout == b''
    stages = [p.read_bytes() for p in sorted(dst.glob('path-*.c'))]
    assert len(stages) == 2 and stages[0] == stages[1]
    assert stages[0] == unobserved_file.read_bytes() == observed_file.read_bytes()
    witnesses = re.findall(rb'F31-owner arm=(\d+) tag=(\d+) old=([0-9/]+) new=([0-9/]+)', read.stderr)
    assert witnesses and all(x == y for _, _, x, y in witnesses)
    if case == 'both-paths':
        assert {arm for arm, tag, _, _ in witnesses if tag == b'3'} == {b'1', b'2'}
        assert b'reached-tags=0x1 admitted-tags=0x3' in read.stderr
        assert b'reached-tags=0x2 admitted-tags=0x3' in read.stderr
        assert len({x for _, _, x, _ in witnesses}) >= 2
    print(case, 0, len(stages), True, True, sha256(stages[0]).hexdigest(), sep='\t')

fixture = inputs / 'both-paths.nl'
ordinary = (out / 'both-paths' / 'path-0.c').read_bytes()
print('control\temit_status\tdeclared_tags_same\tchanged_statement\texisting_preserved\tabsent_uncreated')
dst = out / 'same-tag-altered-plan'
dst.mkdir()
named = dst / 'named.c'
named.write_bytes(sentinel)
before = named.stat()
result = run(observer, fixture, named, dst, 'existing', observe=True, change=True)
after = named.stat()
assert (result.returncode, result.stdout) == (4, b'')
assert b'owner continuations need different C17 plans' in result.stderr
assert named.read_bytes() == sentinel and before.st_ino == after.st_ino and before.st_mtime_ns == after.st_mtime_ns
actual = (dst / 'path-0.c').read_bytes()
altered = (dst / 'path-1.c').read_bytes()
assert actual == ordinary and actual != altered
paired = list(zip(actual.splitlines(), altered.splitlines(), strict=True))
different = [(a.strip(), b.strip()) for a, b in paired if a != b]
assert len(different) == 1, different
old, new = different[0]
assert re.fullmatch(rb'nl_match_value_\d+_\d+ = nl_local_\d+\.f0;', old)
assert new == old.split(b'=')[0] + b'= 0;'
assert all(actual.count(tag) == altered.count(tag) for tag in (b'case 1:', b'case 2:', b'case 3:', b'nl_release_one('))
absent = dst / 'absent.c'
result = run(observer, fixture, absent, dst, 'absent', observe=True, change=True)
assert (result.returncode, result.stdout) == (4, b'') and not absent.exists()
assert b'owner continuations need different C17 plans' in result.stderr
print('same-tag-altered-plan', 4, True, old.decode() + ' -> ' + new.decode(), True, True, sep='\t')
