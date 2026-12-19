from pathlib import Path
import re
import hashlib
import subprocess

root = Path(__file__).resolve().parent
selected = {
    'isolate-extent4-option-fixed-direct',
    'isolate-extent4-option-guarded-bound',
    'isolate-extent4-option-guarded-direct-sum-through-loan',
    'isolate-loop-read-option4',
    'isolate-loop-read-option4-extracted',
    'isolate-after-loop-read-option4',
    'isolate-u8-helper-yes',
    'isolate-u8-helper-no',
    'option-fixed-direct-actual',
    'nominal-guarded-direct-sum-through-loan',
    'result-guarded-direct-sum-through-loan',
}
out = root / 'qualified-controls'
out.mkdir(exist_ok=False)
for stem in sorted(selected):
    original = (root / f'{stem}.nl').read_text()
    index = 0
    def assertion(m):
        global index
        index += 1
        return f'    let result_{index} = {m[1]};\n    assert(result_{index} == {m[2]});'
    source = re.sub(r'    assert\((inspect\(table[^\n]*?\)) == (u8\(\d+\))\);', assertion, original)
    if not index:
        raise ValueError(stem)
    (out / f'{stem}.nl').write_text(source)
for pin, path in {
    'candidate': '/workspace/scratch/p2349/build/newlangc',
    'baseline': '/workspace/scratch/p2343/build/newlangc',
}.items():
    result_dir = out / pin
    result_dir.mkdir(exist_ok=False)
    binary_hash = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    log = [f'{path} {binary_hash}']
    for source in sorted(out.glob('*.nl')):
        counts = []
        for step, options in [('check', ['--check']), ('c17', [])]:
            result = subprocess.run([path, *options, str(source)], capture_output=True, timeout=15)
            (result_dir / f'{source.stem}.{step}.stdout').write_bytes(result.stdout)
            (result_dir / f'{source.stem}.{step}.stderr').write_bytes(result.stderr)
            counts.append(f'{step}={result.returncode}/{len(result.stdout)}B {result.stderr.decode().strip()}')
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        if result.returncode == 0:
            cfile = result_dir / f'{source.stem}.c'
            cfile.write_bytes(result.stdout)
            for cc in ('gcc', '/usr/local/swift/usr/bin/clang', '/usr/bin/clang'):
                if cc != 'gcc' and not Path(cc).is_file():
                    continue
                for opt in ('-O0', '-O2'):
                    native = result_dir / f'{source.stem}-{Path(cc).name}-{opt[1:]}'
                    built = subprocess.run([cc, '-std=c17', '-pedantic-errors', '-Wall',
                                            '-Wextra', '-Werror', opt, str(cfile), '-o', str(native)],
                                           capture_output=True, timeout=15)
                    (result_dir / (native.name + '.build.stderr')).write_bytes(built.stderr)
                    if built.returncode == 0:
                        execution = subprocess.run([str(native)], capture_output=True, timeout=5)
                        (result_dir / (native.name + '.native.stdout')).write_bytes(execution.stdout)
                        (result_dir / (native.name + '.native.stderr')).write_bytes(execution.stderr)
                        counts.append(f'{Path(cc).name}/{opt} {built.returncode}/{execution.returncode}')
                    else:
                        counts.append(f'{Path(cc).name}/{opt} build {built.returncode}: {built.stderr.decode().strip()}')
        log.append(f'{source.stem} {len(source.read_bytes())}B {digest}: {" | ".join(counts)}')
    (result_dir / 'summary.txt').write_text('\n'.join(log) + '\n')
    print('\n'.join(log))
