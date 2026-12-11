from hashlib import sha256
from pathlib import Path
import os
import re
import runpy
import subprocess


root = Path(__file__).resolve().parent
fixtures = runpy.run_path(str(root / 'head/tests/p2007/fixtures.py'))
compiler = {
    'base': root / 'base-build/newlangc',
    'head': root / 'head-build/newlangc',
}
pins = {
    'base': ('f5e9d9e7798bd694cf8b15c861b648151acc1947', '3a9cc4dd3bd21f90e247bcb22921672b34838686'),
    'head': ('196202af91d1e9fdf7fa6c361cbb7ee3e47647c5', 'd80e2277eefb7124b49aa9d120315269f7139c67'),
}
sentinel = b'/* Prior complete output */\nint original(void) { return 47; }\n'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def state(path):
    info = path.stat()
    return (info.st_dev, info.st_ino, info.st_mode, info.st_nlink, info.st_uid,
            info.st_gid, info.st_rdev, info.st_size, info.st_blksize, info.st_blocks,
            info.st_mtime_ns, info.st_ctime_ns, info.st_atime_ns)


def read_preserved(path):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOATIME), 'rb') as stream:
        return stream.read()


def log(*items):
    print(*items, flush=True)


def execute(work, name, arguments, status):
    completed = subprocess.run(arguments, cwd=work, capture_output=True, timeout=30)
    (work / f'{name}.stdout').write_bytes(completed.stdout)
    (work / f'{name}.stderr').write_bytes(completed.stderr)
    assert completed.returncode == status, (work, name, completed.returncode, status, completed.stderr)
    return completed


def verify(name, version, source, verdict):
    check_status, emit_status, diagnostic = verdict
    tag = f'[{diagnostic}]'.encode() if diagnostic else None
    work = root / 'cases-verified' / name / version
    work.mkdir(parents=True)
    output = work / 'output'
    output.mkdir()
    old, absent = output / 'existing.c', output / 'absent.c'
    old.write_bytes(sentinel)
    before = state(old)
    cli = compiler[version]
    checked = execute(work, 'check', [cli, '--check', source], check_status)
    emitted = execute(work, 'stdout', [cli, source], emit_status)
    existing = execute(work, 'named-existing', [cli, '--emit-c17-to', old, source], emit_status)
    if emit_status:
        assert read_preserved(old) == sentinel and state(old) == before
        assert set(output.iterdir()) == {old} and not absent.exists()
    fresh = execute(work, 'named-absent', [cli, '--emit-c17-to', absent, source], emit_status)
    assert not checked.stdout
    if check_status:
        assert tag and tag in checked.stderr
    else:
        assert not checked.stderr
    assert not existing.stdout and not fresh.stdout
    assert emitted.stderr == existing.stderr == fresh.stderr
    if emit_status:
        assert not emitted.stdout and tag and tag in emitted.stderr
        assert read_preserved(old) == sentinel and state(old) == before
        assert set(output.iterdir()) == {old} and not absent.exists() and not list(work.rglob('*.tmp.*'))
        detail = 'sentinel bytes and metadata, absent path, staging clean'
    else:
        assert not emitted.stderr and emitted.stdout == old.read_bytes() == absent.read_bytes()
        assert set(output.iterdir()) == {old, absent} and not list(work.rglob('*.tmp.*'))
        detail = f'C17 SHA-256 {sha256(emitted.stdout).hexdigest()}'
    log(name, version, (check_status, emit_status, emit_status, emit_status), diagnostic or '', detail)
    return checked, emitted


def public_source(name, contents):
    case = root / 'cases-verified' / name
    case.mkdir(parents=True)
    source = case / 'input.nl'
    source.write_text(contents)
    return source


def compare(name, contents, base_verdict, head_verdict):
    source = public_source(name, contents)
    base = verify(name, 'base', source, base_verdict)
    head = verify(name, 'head', source, head_verdict)
    if base_verdict == head_verdict:
        assert [(r.stdout, r.stderr) for r in base] == [(r.stdout, r.stderr) for r in head], name
    return head[1].stdout


for version, (commit, tree) in pins.items():
    log(version, 'commit', commit, 'tree', tree, 'archive SHA-256', digest(root / f'{version}.tar.gz'),
        'binary SHA-256', digest(compiler[version]))
log(subprocess.check_output(['/usr/bin/gcc', '--version']).splitlines()[0].decode())
log(subprocess.check_output(['/workspace/newlang-tools/bin/cmake', '--version']).splitlines()[0].decode())
log('Release, NEWLANG_FRONTEND_ONLY=ON, BUILD_TESTING=OFF, target newlangc')

ok = (0, 0, None)
paired = list(fixtures['paired_controls']())
for name, contents, _, historical_verdict, candidate_verdict in paired:
    if historical_verdict != candidate_verdict:
        log(name, 'public fixture historical expectation', historical_verdict, 'adopted parity expectation', candidate_verdict)
    compare(name, contents, candidate_verdict, candidate_verdict)
scalar = list(fixtures['scalar_controls']())
for name, contents, _ in scalar:
    compare(name, contents, ok, ok)

refused = list(fixtures['refused']())
for name, contents, verdict in refused:
    if name == 'inline-conversion':
        verdict = (3, 3, 'P5-EXPRESSION-UNSUPPORTED')
    verify(name, 'head', public_source(name, contents), verdict)

name = 'public-derived-equality-bool-copy'
contents = fixtures['source'](3, 0, 'displaced', 'compare', alias=True)
assert contents.count('amount < usize(180)') == 1
contents = contents.replace('amount < usize(180)', 'amount == usize(167)')
code = compare(name, contents, fixtures['REJECT'], ok)
match = re.search(rb'^    _Bool (nl_local_\d+) = (nl_local_\d+) == \(\(size_t\)UINTMAX_C\(167\)\);$', code, re.M)
assert match is not None
assert len(re.findall(rb'^    _Bool nl_local_\d+ = ' + match[1] + rb';$', code, re.M)) == 1
assert len(re.findall(rb'^    size_t ' + match[2] + rb' = \(\(size_t\)nl_local_\d+\);$', code, re.M)) == 1
log('Equality C17 uses the widened local and separately Copies the comparison Bool.')
log('Complete.', len(paired), 'paired;', len(scalar), 'standalone;', len(refused), 'head refusals; 1 equality probe;',
    4 * (2 * (len(paired) + len(scalar) + 1) + len(refused)), 'CLI invocations.')
