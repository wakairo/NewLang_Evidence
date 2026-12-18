import hashlib
import json
import resource
import subprocess
import sys
from pathlib import Path

resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
compiler, observer, case_dir, output = map(Path, sys.argv[1:5])
host = sys.argv[5] if len(sys.argv) > 5 else 'gcc'
output.mkdir(parents=True, exist_ok=False)


def run(directory, label, *args):
    argv = [str(x) for x in args]
    try:
        p = subprocess.run(argv, capture_output=True, timeout=30)
        result, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as p:
        result, out, err = 'timeout', p.stdout or b'', p.stderr or b''
    (directory / f'{label}.out').write_bytes(out)
    (directory / f'{label}.err').write_bytes(err)
    (directory / f'{label}.json').write_text(json.dumps({'argv': argv, 'status': result,
        'stdout_bytes': len(out), 'stderr_bytes': len(err)}, ensure_ascii=False) + '\n')
    return result, out, err


results = []
for source in sorted(case_dir.glob('*.nl')):
    case = output / source.stem
    case.mkdir()
    check, _, cd = run(case, 'check', compiler, '--check', source)
    owned = run(case, 'owned', observer, source)[0] if check == 0 else None
    emit, code, ed = run(case, 'emit', compiler, source)
    dst = case / 'emitted.c'
    expected = b'p2316 stable previous output\0\xff\n'
    dst.write_bytes(expected)
    inode = dst.stat().st_ino
    named, _, _ = run(case, 'named', compiler, '--emit-c17-to', dst, source)
    host_native = []
    if emit == named == 0 and code == dst.read_bytes():
        for opt in ('0', '2'):
            exe = case / f'native-{opt}'
            status = run(case, f'host-{opt}', host, '-std=c17', '-pedantic-errors', '-Wall', '-Wextra',
                         '-Werror', f'-O{opt}', dst, '-o', exe)[0]
            host_native.append((status, run(case, f'native-{opt}', exe)[0] if status == 0 else None))
            exe.unlink(missing_ok=True)
    first = (cd or ed).decode(errors='replace').splitlines()[:1]
    row = {'file': source.name, 'bytes': source.stat().st_size,
           'sha256': hashlib.sha256(source.read_bytes()).hexdigest(), 'check': check,
           'owned': owned, 'emit': emit, 'c_bytes': len(code), 'named': named,
           'retained': dst.stat().st_ino == inode and dst.read_bytes() == expected,
           'native_O0_O2': host_native, 'first_diagnostic': first}
    results.append(row)
    print(json.dumps(row, ensure_ascii=False), flush=True)
(output / 'results.json').write_text(json.dumps(results, indent=2, ensure_ascii=False) + '\n')
