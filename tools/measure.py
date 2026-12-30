import csv
import hashlib
import os
import re
from pathlib import Path
import subprocess
import sys

base, observed, sources, out = (Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
fixed=['loan-open-local','loan-closed-local','loan-open-relay','loan-closed-relay']
profiles=['loan-closed-local','loan-closed-relay','edge-true','edge-false',
          'edge-return-true','edge-return-false','edge-same-numeric-id']
sentinel=b'Keep this output across refusal.\n'

def call(cc, source, entrance, profile, name, absent=False):
    work=out/name
    work.mkdir()
    output=work/'named.c'
    if not absent:
        output.write_bytes(sentinel)
        before=output.stat()
    mode=['--check'] if entrance=='check' else ['--emit-c17-to',str(output)]
    p=subprocess.run([cc,*mode,source],capture_output=True,timeout=45,
                     env=dict(os.environ,LC_ALL='C'))
    (work/'stdout').write_bytes(p.stdout)
    (work/'stderr').write_bytes(p.stderr)
    lines=p.stderr.decode().splitlines()
    operational=[l for l in lines if not l.startswith(('DONOR ','CALL-RESULT '))]
    reads=[l for l in lines if l.startswith(profile+' ')]
    preserved=not output.exists() if absent else (
        output.exists() and output.read_bytes()==sentinel and before.st_ino==output.stat().st_ino
        and before.st_mtime_ns==output.stat().st_mtime_ns)
    return p.returncode,p.stdout,operational,output.read_bytes() if output.exists() else None,reads,preserved

def donor(line):
    words=line.split()
    return words[1],dict(field.split('=') for field in words[3:])

with (out/'loans.tsv').open('w') as o:
    w=csv.writer(o,delimiter='\t',lineterminator='\n')
    w.writerow(('case','entry','status','diagnostic','before_available','after_available','before_place_live','after_place_live',
                'package','root','incarnation','allocation','domain','live_loans','published_output_sha256'))
    for case in fixed:
        source=sources/'inputs'/(case+'.nl')
        for entrance in ('check','emit'):
            a,b=[call(cc,source,entrance,'DONOR',f'{case}-{entrance}-{key}')
                 for key,cc in [('base',base),('observed',observed)]]
            assert a[:4]==b[:4],(case,entrance)
            states=[donor(l) for l in b[4]]
            assert states and states[0][0]=='before',(case,states)
            close='-closed-' in case
            before,after=states[0][1],states[1][1]
            if close:
                assert b[0]==0 and states[1][0]=='consumed'
                assert (before['place_live'],after['place_live'],after['current'],after['owner_place'])==('1','0','0','0')
                assert (before["available"],after["available"])==("0","1")
                for key in ('package','members','root','incarnation','alloc','domain','root_live','domain_live'):
                    assert before[key]==after[key],(case,key)
            else:
                assert len(states)==2 and b[0]==3 and states[1][0]=='rejected'
                assert before==after and before['loans'] and a[5] and b[5],(case,entrance,states)
                x,y=[call(cc,source,entrance,'DONOR',f'{case}-{entrance}-absent-{key}',True)
                     for key,cc in [('base',base),('observed',observed)]]
                assert x[:4]==y[:4] and x[5] and y[5]
            diag=re.search(r'error(?:\([^\n]*?\))?\[([^\]\n]+)\]', '\n'.join(b[2]))
            if not close:
                assert diag and diag.group(1)=='P3-REF-CONFLICT'
            w.writerow((case,entrance,b[0],diag.group(1) if diag else '',before['available'],after['available'],
                        before['place_live'],after['place_live'],before['package'],before['root'],
                        before['incarnation'],before['alloc'],before['domain'],before['loans'],
                        hashlib.sha256(b[3]).hexdigest() if b[3] and b[3]!=sentinel else '-'))

with (out/'publication.tsv').open('w') as o:
    w=csv.writer(o,delimiter='\t',lineterminator='\n')
    w.writerow(('case','entry','status','body_commit_count','concrete_world_seal_path_count'))
    for case in profiles:
        for entrance in ('check','emit'):
            source=sources/'inputs'/(case+'.nl')
            a,b=[call(cc,source,entrance,'CALL-RESULT',f'calls-{case}-{entrance}-{key}')
                 for key,cc in [('base',base),('observed',observed)]]
            assert a[:4]==b[:4] and b[0]==0,(case,entrance)
            selected=[l for l in b[4] if 'symbolic=0:0' in l and 'world-seal=1' in l]
            w.writerow((case,entrance,b[0],len(b[4]),len(selected)))
