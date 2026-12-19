from pathlib import Path
import hashlib
import subprocess
import sys

root = Path(__file__).resolve().parent

for pin, path in {
    'candidate': '/workspace/scratch/p2349/build/newlangc',
    'baseline': '/workspace/scratch/p2343/build/newlangc',
}.items():
    out = root / f'first-{pin}'
    out.mkdir(exist_ok=False)
    binary_hash = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    with (out / 'identity.txt').open('w') as identity:
        identity.write(f'{path} {binary_hash}\n')
    with (out / 'summary.txt').open('w') as summary:
        for source in sorted(root.glob('*.nl')):
            counts = []
            for step, options in [('check', ['--check']), ('c17', [])]:
                result = subprocess.run([path, *options, str(source)], capture_output=True, timeout=15)
                (out / f'{source.stem}.{step}.stdout').write_bytes(result.stdout)
                (out / f'{source.stem}.{step}.stderr').write_bytes(result.stderr)
                counts.append(f'{step}={result.returncode}/{len(result.stdout)}B {result.stderr.decode().strip()}')
            summary.write(f'{source.stem}: {" | ".join(counts)}\n')
    print(pin, binary_hash)
    print((out / 'summary.txt').read_text())
