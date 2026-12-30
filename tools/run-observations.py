"""Compare read-only and single-omission test controls with ordinary entrances."""
from pathlib import Path
import csv
import hashlib
import os
import re
import subprocess
import sys

base, reader, inputs, out=(Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
basic=('loan-open-local','loan-open-relay','loan-closed-local','loan-closed-relay',
       'edge-true','edge-false','edge-return-true','edge-return-false','edge-same-numeric-id')
selected=('N2-typed-true','N2-typed-false','same-owner-true','same-owner-false',
          'R1-then-true','R1-then-false','owner-entry-true','owner-entry-false','owner-entry-mixed-true','owner-entry-mixed-false','NEG-EXIT','public-h06','public-h17','h06-owned-arm-early-after-close','h17-owned-arm-early-after-close')
omissions={
    'ordinary': ('loan-closed-relay',),
    'world': tuple(n for n in basic if not n.startswith('loan-open')),
    'early': ('edge-return-true','edge-return-false','R1-then-true','R1-then-false','public-h06','public-h17','h06-owned-arm-early-after-close','h17-owned-arm-early-after-close'),
    'join': ('N2-typed-true','N2-typed-false','same-owner-true','same-owner-false',
             'owner-entry-true','owner-entry-false','owner-entry-mixed-true','owner-entry-mixed-false'),
    'loop-state': ('public-h06','public-h17','h06-owned-arm-early-after-close','h17-owned-arm-early-after-close'),
    'join-other': ('owner-entry-mixed-true','owner-entry-mixed-false','same-owner-true','same-owner-false'),
}
mark=b'Named output sentinel.\n'
error=re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')

def evaluate(compiler, case, entry, mode):
    folder=out/mode/(case+'-'+entry)
    folder.mkdir(parents=True)
    output=folder/'output.c'
    output.write_bytes(mark)
    before=output.stat()
    args=['--check'] if entry=='check' else ['--emit-c17-to',str(output)]
    env=dict(os.environ,LC_ALL='C',F29_CARRIER_MODE=mode)
    p=subprocess.run([compiler,*args,inputs/(case+'.nl')],capture_output=True,timeout=45,env=env)
    (folder/'stdout').write_bytes(p.stdout)
    (folder/'stderr').write_bytes(p.stderr)
    stdout,diagnostics=p.stdout,b'\n'.join(line for line in p.stderr.splitlines() if not line.startswith(b'F29 '))
    logs=[line.decode() for line in p.stderr.splitlines() if line.startswith(b'F29 ')]
    new=output.stat()
    preserved=(output.read_bytes()==mark and before.st_ino==new.st_ino and before.st_mtime_ns==new.st_mtime_ns)
    first=error.search(diagnostics)
    return p.returncode,stdout,diagnostics,hashlib.sha256(output.read_bytes()).hexdigest(),logs,preserved,first.group(1).decode() if first else '-'

with (out/'observations.tsv').open('w') as summary:
    w=csv.writer(summary,delimiter='\t',lineterminator='\n')
    w.writerow(('case','entry','status','first','frames','selections','binding_permits','owner_entry','projected','closed_dropped','c17_loop_parent','emit_sha256'))
    ordinary={}
    for case in (*basic,*selected):
        for entry in ('check','emit'):
            a=evaluate(base,case,entry,'base')
            b=evaluate(reader,case,entry,'reading')
            assert a[:4]==b[:4],(case,entry,a,b)
            if a[0]:
                assert a[5] and b[5]
            ordinary[case,entry]=a
            events=[sum(x.startswith('F29 '+tag+' ') for x in b[4]) for tag in
                    ('frame','select','binding_permit','owner_entry','projected_returns','closed_dropped','c17_loop_parent')]
            w.writerow((case,entry,b[0],b[6],*events,b[3] if entry=='emit' and b[0]==0 else '-'))
with (out/'omissions.tsv').open('w') as summary:
    w=csv.writer(summary,delimiter='\t',lineterminator='\n')
    w.writerow(('omission','case','entry','original_exit','test_exit','first','required_omission_reached','output_equal','refusal_preserved'))
    for mode,cases in omissions.items():
        for case in cases:
            for entry in ('check','emit'):
                a=ordinary[case,entry]
                b=evaluate(reader,case,entry,mode)
                touched=any('omitted ' in x or 'substituted real opposite' in x or (mode=='early' and 'recorded=0' in x) for x in b[4])
                w.writerow((mode,case,entry,a[0],b[0],b[6],touched,a[3]==b[3],b[5] if b[0] else '-'))
