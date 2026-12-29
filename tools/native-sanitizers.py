"""Rerun known accepted C outputs with ASan/UBSan and the frozen ledger."""
import argparse
import json
import os
from pathlib import Path
import subprocess

p=argparse.ArgumentParser()
p.add_argument('run',type=Path)
p.add_argument('oracle',type=Path)
p.add_argument('trace',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
directory=a.run.resolve(strict=True)
oracle=json.loads(a.oracle.read_text())
trace=a.trace.resolve(strict=True)
matrix=json.loads((directory/'matrix.json').read_text())
runs={}
for case,row in matrix.items():
    if row['check']['exit']!=0:
        continue
    work=directory/case
    runs[case]={}
    for opt in ('O0','O2'):
        binary=work/f'san-{opt}'
        options=['gcc-14','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror','-'+opt,
                 '-fsanitize=address,undefined','-fno-sanitize-recover=all','-g','-fno-pie','-no-pie',
                 work/'out.c']
        if oracle[case].get('trace'):
            options.extend([trace,'-Wl,--wrap=malloc,--wrap=calloc,--wrap=aligned_alloc,--wrap=free'])
        options.extend(['-o',binary])
        built=subprocess.run(options,capture_output=True,text=True,timeout=40)
        (work/f'san-build-{opt}.stderr').write_text(built.stderr)
        if built.returncode:
            raise RuntimeError((case,opt,built.stderr))
        for fault, expected in oracle[case].get('trace',{'0':None}).items():
            phase=f'{opt}-{fault}'
            proc=subprocess.run([binary],env=dict(os.environ,TRACK_F_FAIL_AT=fault),
                                capture_output=True,text=True,timeout=20)
            (work/f'san-run-{phase}.stdout').write_text(proc.stdout)
            (work/f'san-run-{phase}.stderr').write_text(proc.stderr)
            want='' if expected is None else 'TRACK_F '+expected+'\n'
            if proc.returncode or proc.stderr!=want:
                raise RuntimeError((case,phase,proc.returncode,proc.stderr))
            runs[case][phase]={'exit':proc.returncode,'trace':expected}
a.output.write_text(json.dumps(runs,indent=2)+'\n')
print(a.run,sum(len(rows) for rows in runs.values()))
