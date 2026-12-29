"""Record status, first diagnostic, elapsed time and Linux peak RSS per CLI invocation."""
from hashlib import sha256
from pathlib import Path
import os
import re
import subprocess
import sys
from time import monotonic

compiler, output = (Path(arg).resolve() for arg in sys.argv[1:3])
check_only = '--check-only' in sys.argv[3:]
files = tuple(Path(a).resolve() for a in sys.argv[3:] if a != '--check-only')
output.mkdir(exist_ok=False)

def observe(file, mode, *options):
    stdout = output / f'{file.stem}.{mode}.stdout'
    stderr = output / f'{file.stem}.{mode}.stderr'
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    actions = ((os.POSIX_SPAWN_OPEN, 1, str(stdout), flags, 0o600),
               (os.POSIX_SPAWN_OPEN, 2, str(stderr), flags, 0o600))
    start = monotonic()
    pid = os.posix_spawn(compiler, [str(compiler), *options, str(file)], os.environ,
                         file_actions=actions)
    _, status, usage = os.wait4(pid, 0)
    code = os.waitstatus_to_exitcode(status)
    first = re.search(rb'\[([A-Z0-9-]+)\]', stderr.read_bytes())
    print(file.name, mode, code, first[1].decode() if first else '-',
          f'{monotonic()-start:.6f}', usage.ru_maxrss, sep='\t', flush=True)
    return code, stdout

print(f'compiler\t{sha256(compiler.read_bytes()).hexdigest()}\t{compiler}')
print('source\tmode\texit\tfirst_diagnostic\twall_seconds\tpeak_rss_kib', flush=True)
for file in files:
    check, _ = observe(file, 'check', '--check')
    if check_only or check != 0 or file.name == 'B19.nl':
        continue
    c17, source = observe(file, 'c17')
    if c17 != 0:
        continue
    target = output / f'{file.stem}.native'
    host = subprocess.run(['gcc-14', '-x', 'c', '-std=c17', '-pedantic-errors', '-Wall',
                           '-Wextra', '-Werror', '-O2', str(source), '-o', str(target)],
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    (output / f'{file.stem}.gcc.stderr').write_bytes(host.stderr)
    print(file.name, 'gcc', host.returncode, '-', '-', '-', sep='\t', flush=True)
    if host.returncode != 0:
        continue
    native = subprocess.run([str(target)], capture_output=True, timeout=60)
    (output / f'{file.stem}.native.stdout').write_bytes(native.stdout)
    (output / f'{file.stem}.native.stderr').write_bytes(native.stderr)
    print(file.name, 'native', native.returncode, '-', '-', '-', sep='\t', flush=True)
