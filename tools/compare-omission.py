"""Compare the ordinary public entrances with an isolated omitted-seal build."""
import csv
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys

base, control, source_root, out=(Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
sentinel=b'Sentinel for refused named output.\n'
cases=('loan-closed-local','loan-closed-relay','edge-true','edge-false',
       'edge-return-true','edge-return-false','edge-same-numeric-id')
with (out/'comparison.tsv').open('w') as summary:
    fields=csv.writer(summary,lineterminator='\n',delimiter='\t')
    fields.writerow(('case','entry','base_exit','test_exit','base_first','test_first',
                     'outputs_identical','test_rejected_output_preserved'))
    for case in cases:
        source=source_root/'inputs'/(case+'.nl')
        for entry in ('check','emit'):
            data=[]
            for name,compiler in [('base',base),('test',control)]:
                dest=out/f'{case}-{entry}-{name}'
                dest.mkdir()
                path=dest/'named.c'
                path.write_bytes(sentinel)
                before=path.stat()
                argv=['--check'] if entry=='check' else ['--emit-c17-to',str(path)]
                p=subprocess.run([compiler,*argv,source],capture_output=True,timeout=45,
                                 env=dict(os.environ,LC_ALL='C'))
                (dest/'stdout').write_bytes(p.stdout)
                (dest/'stderr').write_bytes(p.stderr)
                diag=re.search(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]',p.stderr)
                payload=path.read_bytes()
                after=path.stat()
                kept=payload==sentinel and before.st_ino==after.st_ino and before.st_mtime_ns==after.st_mtime_ns
                data.append((p.returncode,diag.group(1).decode() if diag else '',
                             hashlib.sha256(payload).hexdigest(),kept))
            a,b=data
            assert a[0]==0
            if b[0]!=0:
                assert b[3]
            fields.writerow((case,entry,a[0],b[0],a[1],b[1],a[2]==b[2],b[3] if b[0] else '-'))
