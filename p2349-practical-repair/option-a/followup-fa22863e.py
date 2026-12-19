from pathlib import Path
import hashlib
import shutil
import subprocess

root = Path(__file__).resolve().parent
out = root / 'followup-fa22863e'
out.mkdir(exist_ok=False)
binary = Path('/workspace/scratch/p2349/build/newlangc')
initial_binary = hashlib.sha256(binary.read_bytes()).hexdigest()
original = root / 'minimal' / 'inside-loop.nl'
paths = sorted((root / 'minimal').glob('*.nl')) + sorted((root / 'qualified-controls').glob('*.nl'))
terminating = out / 'terminating-arm.nl'
source = original.read_text()
terminal = source.replace('Some(value) => { value }, None => { u8(79) }',
                          'Some(value) => { break value; }, None => { u8(79) }')
assert source != terminal
terminating.write_text(terminal)
paths += [terminating]
log = [f'{binary} {initial_binary}']
for index, source in enumerate(paths):
    stem = f'{index:02d}-{source.stem}'
    checks = []
    for step, opts in [('CHECK', ['--check']), ('C17', [])]:
        cp = subprocess.run([str(binary), *opts, str(source)], capture_output=True, timeout=15)
        (out / f'{stem}.{step}.stdout').write_bytes(cp.stdout)
        (out / f'{stem}.{step}.stderr').write_bytes(cp.stderr)
        checks.append(f'{step}={cp.returncode}/{len(cp.stdout)}B {cp.stderr.decode().strip()}')
    if cp.returncode == 0:
        cfile = out / f'{stem}.c'
        cfile.write_bytes(cp.stdout)
        named_path = out / f'{stem}.named.c'
        named = subprocess.run([str(binary), '--emit-c17-to', str(named_path), str(source)],
                               capture_output=True, timeout=15)
        checks.append(f'named={named.returncode} byte_equal={named_path.exists() and named_path.read_bytes() == cp.stdout}')
        (out / f'{stem}.named.stderr').write_bytes(named.stderr)
        for cc in ('gcc', 'clang', 'clang-23', 'clang-19'):
            if not shutil.which(cc):
                continue
            for opt in ('-O0', '-O2'):
                native = out / f'{stem}-{cc}-{opt[1:]}'
                built = subprocess.run([cc, '-std=c17', '-pedantic-errors', '-Wall', '-Wextra', '-Werror',
                                        opt, str(cfile), '-o', str(native)],
                                       capture_output=True, timeout=15)
                (out / f'{native.name}.build.stderr').write_bytes(built.stderr)
                if built.returncode == 0:
                    run = subprocess.run([str(native)], capture_output=True, timeout=5)
                    (out / f'{native.name}.native.stdout').write_bytes(run.stdout)
                    (out / f'{native.name}.native.stderr').write_bytes(run.stderr)
                    checks.append(f'{cc}/{opt}={built.returncode}/{run.returncode}')
                else:
                    checks.append(f'{cc}/{opt} build={built.returncode} {built.stderr.decode().strip()}')
    else:
        marker = b'preserve output bytes\n'
        sentinel = out / f'{stem}.named'
        absent = out / f'{stem}.missing'
        sentinel.write_bytes(marker)
        st = sentinel.stat()
        for dest in (sentinel, absent):
            refusal = subprocess.run([str(binary), '--emit-c17-to', str(dest), str(source)],
                                     capture_output=True, timeout=15)
            (out / f'{dest.name}.stderr').write_bytes(refusal.stderr)
            (out / f'{dest.name}.stdout').write_bytes(refusal.stdout)
            checks.append(f'{dest.suffix}={refusal.returncode}/{len(refusal.stdout)}B')
        assert sentinel.read_bytes() == marker
        assert (st.st_ino, st.st_mtime_ns) == (sentinel.stat().st_ino, sentinel.stat().st_mtime_ns)
        assert not absent.exists()
        checks.append('present bytes+inode+mtime preserved; absent absent')
    log.append(f'{stem} {source.relative_to(root)} {source.stat().st_size}B {hashlib.sha256(source.read_bytes()).hexdigest()} | ' + ' | '.join(checks))
assert initial_binary == hashlib.sha256(binary.read_bytes()).hexdigest()
(out / 'summary.txt').write_text('\n'.join(log) + '\n')
print('\n'.join(log))
