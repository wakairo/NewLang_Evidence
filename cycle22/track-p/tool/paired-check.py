"""Alternate fixed Release CLIs on one immutable normal-source CHECK input."""
from hashlib import sha256
import os
from pathlib import Path
import re
import sys
from time import monotonic

source, folder = (Path(arg).resolve() for arg in sys.argv[1:3])
compilers = [Path(arg).resolve() for arg in sys.argv[3:]]
folder.mkdir(exist_ok=False)
print('source_sha256\t' + sha256(source.read_bytes()).hexdigest())
for binary in compilers:
    print('binary\t' + sha256(binary.read_bytes()).hexdigest() + '\t' + str(binary))
print('round\tcompiler_index\texit\tfirst_diagnostic\twall_seconds\tuser_seconds\tsystem_seconds\tpeak_rss_kib', flush=True)
for round_number in range(1, 4):
    for index, binary in enumerate(compilers, 1):
        output = folder / f'{round_number}-{index}.stderr'
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        actions = ((os.POSIX_SPAWN_OPEN, 1, os.devnull, os.O_WRONLY, 0o600),
                   (os.POSIX_SPAWN_OPEN, 2, str(output), flags, 0o600))
        start = monotonic()
        pid = os.posix_spawn(binary, [str(binary), '--check', str(source)], os.environ,
                             file_actions=actions)
        _, status, used = os.wait4(pid, 0)
        diagnostic = re.search(rb'\[([A-Z0-9-]+)\]', output.read_bytes())
        print(round_number, index, os.waitstatus_to_exitcode(status),
              diagnostic[1].decode() if diagnostic else '-', f'{monotonic()-start:.6f}',
              f'{used.ru_utime:.6f}', f'{used.ru_stime:.6f}', used.ru_maxrss,
              sep='\t', flush=True)
