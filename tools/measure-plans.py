"""Check that only equal staged C17 plans reach a named output."""
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys

built, fixtures, out = (Path(a).resolve() for a in sys.argv[1:])
out.mkdir()
plain = built / 'build-head' / 'newlangc'
observed = built / 'build-observed' / 'newlangc'
sentinel = b'F2656 C destination\n'
cases = [('and-right', 0, 2), ('or-right', 0, 2), ('and-skip', 0, 0),
         ('or-skip', 0, 0), ('different-c17', 4, 2), ('different-c17-p', 4, 2)]
print('case\texit\tplans\tplan_passes\tbyte_equal\tpublic_same\tpath_sha256\tprotected')
for name, want, count in cases:
    directory = out / name
    directory.mkdir()
    snapshots = directory / 'staged'
    snapshots.mkdir()
    source = fixtures / (name + '.nl')
    target = directory / 'named.c'
    outputs = []
    preserved = '-'
    passes = 0
    for label, compiler in [('plain', plain), ('observed', observed)]:
        target.write_bytes(sentinel)
        before = target.stat()
        env = dict(os.environ, LC_ALL='C')
        if label == 'observed':
            env['F2656_CAPTURE'] = str(snapshots)
        result = subprocess.run([compiler, '--emit-c17-to', target, source],
                                env=env, capture_output=True, timeout=60)
        (directory / (label + '.stdout')).write_bytes(result.stdout)
        (directory / (label + '.stderr')).write_bytes(result.stderr)
        data = target.read_bytes()
        outputs.append((result.returncode, result.stdout, data, b''.join(
            line for line in result.stderr.splitlines(keepends=True)
            if not line.startswith(b'F2656 '))))
        assert (result.returncode, result.stdout) == (want, b''), (name, label, result)
        if want:
            after = target.stat()
            assert data == sentinel and before.st_ino == after.st_ino and before.st_mtime_ns == after.st_mtime_ns
            assert b'owner continuations need different C17 plans' in result.stderr
            preserved = 'yes'
        if label == 'observed':
            observed_events = [line for line in result.stderr.splitlines() if line.startswith(b'F2656 ')]
            if count:
                passes, remainder = divmod(len(observed_events), count)
                assert passes and not remainder
                first = observed_events[:count]
                assert observed_events == first * passes
                assert all(line.startswith(f'F2656 stage={i} evidence=3 '.encode()) and
                           line.endswith(b'captured=1') for i, line in enumerate(first))
            else:
                assert not observed_events
    assert outputs[0] == outputs[1], name
    staged = [p.read_bytes() for p in sorted(snapshots.glob('path-*.c'))]
    assert len(staged) == count
    agrees = '-'
    signatures = '-'
    if count:
        equal = staged[0] == staged[1]
        agrees = str(equal)
        assert equal == (want == 0)
        if equal:
            assert staged[0] == outputs[0][2]
        else:
            assert all(b'default: abort()' in candidate for candidate in staged)
            assert staged[0].count(b'case 1:') != staged[1].count(b'case 1:')
        signatures = ','.join(sha256(block).hexdigest() for block in staged)
    print(name, want, count, passes, agrees, True, signatures, preserved, sep='\t')
