from pathlib import Path
import os
import subprocess
import time

root = Path.cwd()
def run(folder, label, args, environ=None):
    start = time.monotonic()
    with (folder / (label + '.stdout')).open('wb') as out, (folder / (label + '.stderr')).open('wb') as err:
        proc = subprocess.Popen(args, cwd=folder, env=environ, stdout=out, stderr=err)
        _, status, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)
    (folder / (label + '.exit')).write_text(f'{proc.returncode}\n')
    (folder / (label + '.time')).write_text(f'wall={time.monotonic()-start:.6f} RSS_KiB={usage.ru_maxrss}\n')

for side in ('base', 'head'):
    compiler = root / f'build-{side}' / 'newlangc'
    for kind in ('s30', 'ffi'):
        folder = root / f'native-{side}' / kind
        folder.mkdir(exist_ok=True,parents=True)
        ffi = root / 'evidence/ffi'
        program = root / 'S30.pank' if kind == 's30' else ffi / 'sequence.nl'
        run(folder, 'check', [compiler, '--check', program])
        run(folder, 'audit', [compiler, '--audit-summaries', program])
        if kind == 's30':
            run(folder, 'emit', [compiler, '--emit-c17-to', 'out.c', program])
        else:
            run(folder, 'emit', [compiler, '--emit-c-library', 'lib', program, '--c-header', 'driver.h'])
        for opt in ('O0', 'O2'):
            cc = ['gcc-14','-std=c17','-pedantic-errors','-' + opt]
            if kind == 's30':
                cc += ['out.c', root / 'count-alloc.c',
                       '-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free']
            else:
                cc += ['-I', ffi, '-I', '.', 'lib.c', 'lib_extern.c', ffi / 'driver.c', root / 'trace.c',
                       '-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc,--wrap=free']
            binary = 'run-' + opt
            run(folder, 'cc-' + opt, cc + ['-o', binary])
            if (folder / binary).is_file():
                if kind == 's30':
                    run(folder, 'native-' + opt, ['./' + binary])
                else:
                    for trial in ('0','1'):
                        run(folder, f'native-{opt}-{trial}', ['./' + binary],
                            dict(os.environ, TRACK_F_FAIL_AT=trial))
