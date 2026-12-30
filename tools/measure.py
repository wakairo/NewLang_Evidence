"""Compare fixed source through both public entrances and isolated record controls."""
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import subprocess
import sys

plain, observer, fixtures, out=(Path(arg).resolve() for arg in sys.argv[1:])
out.mkdir()
cases=json.loads((fixtures/'oracle.json').read_text())
positive_owner=('N2-typed-true','N2-typed-false','R1-then-true','R1-then-false',
                'same-owner-true','same-owner-false','owner-entry-mixed-true','owner-entry-mixed-false')
sentinel=b'Existing C output must be preserved.\n'
diagnostic=re.compile(rb'error(?:\([^\n]*?\))?\[([^\]\n]+)\]')

def run(compiler, name, entrance, mode, absent=False):
    target=out/mode/(f'{name}-{entrance}' + ('-absent' if absent else ''))
    target.mkdir(parents=True)
    output=target/'named.c'
    if not absent:
        output.write_bytes(sentinel)
        before=output.stat()
    flag=['--check'] if entrance=='check' else ['--emit-c17-to',str(output)]
    env=dict(os.environ,LC_ALL='C',F29_CARRIER_MODE=mode)
    process=subprocess.run([compiler,*flag,fixtures/'inputs'/(name+'.nl')],
                           capture_output=True,timeout=45,env=env)
    (target/'stdout').write_bytes(process.stdout)
    (target/'stderr').write_bytes(process.stderr)
    raw=process.stderr.splitlines()
    trace=[x.decode() for x in raw if x.startswith((b'F29 ',b'F30 '))]
    reasons=b'\n'.join(x for x in raw if not x.startswith((b'F29 ',b'F30 ')))
    first=diagnostic.search(reasons)
    content=output.read_bytes() if output.exists() else None
    if absent:
        kept=not output.exists()
    else:
        kept=(output.exists() and content==sentinel and
              output.stat().st_ino==before.st_ino and
              output.stat().st_mtime_ns==before.st_mtime_ns)
    return (process.returncode, process.stdout, reasons, content, trace, kept,
            first.group(1).decode() if first else '-')

def count(lines, prefix):
    return sum(x.startswith(prefix) for x in lines)

with (out/'observations.tsv').open('w') as a,(out/'controls.tsv').open('w') as b:
    aw,bw=(csv.writer(f,delimiter='\t',lineterminator='\n') for f in (a,b))
    aw.writerow(('case','entry','exit','first','real_frames','replay_reads','field_reads','exit_skips',
                 'actual_results','body_commits','c17_entry','c17_grants','c17_sha256'))
    bw.writerow(('case','entry','mode','original_exit','test_exit','first','mode_sites',
                'exit_scans_without_marker','actual_results','body_commits','output_equal','kept_if_refused'))
    for case,plan in cases.items():
        for entrance in ('check','emit'):
            plain_result=run(plain,case,entrance,'plain')
            viewed=run(observer,case,entrance,'observe')
            assert plain_result[:4]==viewed[:4],(case,entrance,plain_result,viewed)
            code=plan['check']['head']
            assert plain_result[0]==code,(case,entrance,plain_result[0])
            if code:
                assert not plain_result[1] and plain_result[5] and viewed[5]
                missing_a=run(plain,case,entrance,'plain',True)
                missing_b=run(observer,case,entrance,'observe',True)
                assert missing_a[:4]==missing_b[:4] and missing_a[5] and missing_b[5]
            events=viewed[4]
            dest_hash=hashlib.sha256(viewed[3]).hexdigest() if entrance=='emit' and code==0 else '-'
            aw.writerow((case,entrance,code,viewed[6],count(events,'F29 frame '),
                         count(events,'F30 replay_read '),
                         sum('asks_details=1' in line for line in events),
                         count(events,'F30 exit_scan '),
                         count(events,'F30 function_result definition=0 '),
                         sum(x.startswith('F30 body_published ') and 'definition=0' in x for x in events),
                         count(events,'F30 entry_evidence '),count(events,'F30 emit grants '),dest_hash))
            if case not in positive_owner:
                continue
            for mode in ('join','join-other'):
                mutant=run(observer,case,entrance,mode)
                log=mutant[4]
                hits=sum(x.startswith(('F29 omitted join-select ','F29 substituted real opposite arm ')) for x in log)
                assert hits>0,(case,entrance,mode)
                if mutant[0]:
                    assert mutant[5]
                bw.writerow((case,entrance,mode,code,mutant[0],mutant[6],hits,
                            sum(x.startswith('F30 exit_scan ') and 'skipped=0' in x for x in log),
                            count(log,'F30 function_result definition=0 '),
                            sum(x.startswith('F30 body_published ') and 'definition=0' in x for x in log),
                            mutant[3]==plain_result[3],mutant[5] if mutant[0] else '-'))
