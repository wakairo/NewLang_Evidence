"""Run frozen source controls against a fixed compiler."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('compiler',type=Path)
p.add_argument('evidence',type=Path)
p.add_argument('side',choices=['base','head'])
p.add_argument('trace',type=Path)
p.add_argument('out',type=Path)
p.add_argument('--san',action='store_true')
args=p.parse_args()
cc,args_evidence,trace,out=(args.compiler.resolve(),args.evidence.resolve(),args.trace.resolve(),args.out.resolve())
out.mkdir()
sentinel=b'F: existing C17 output remains byte-for-byte unchanged\n'

def hashfile(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def run(path, name, argv, env=None):
    before=time.monotonic()
    v=subprocess.run(argv,cwd=path,capture_output=True,timeout=45,env=env)
    err=v.stderr.decode('utf-8','replace')
    diagnostic=re.search(r'error(?:\([^\n]*?\))?\[([^\]\n]+)\]',err)
    (path/(name+'.stdout')).write_bytes(v.stdout)
    (path/(name+'.stderr')).write_bytes(v.stderr)
    return dict(argv=list(map(str,argv)),exit=v.returncode,first=diagnostic.group(1) if diagnostic else None,
                seconds=round(time.monotonic()-before,6))

cases=json.loads((args_evidence/'oracle.json').read_text())
rows={}
count=Counter()
for n,plan in cases.items():
    src=args_evidence/'inputs'/(n+'.nl')
    here=out/n
    here.mkdir()
    dest=here/'out.c'
    dest.write_bytes(sentinel)
    before=dest.stat()
    row={'input_sha256':hashfile(src),'expected':plan,'check':run(here,'check',[cc,'--check',src]),
         'emit':run(here,'emit',[cc,'--emit-c17-to',dest,src])}
    expected=plan['check'][args.side]
    if isinstance(expected,int):
        expected=[expected,expected]
    good=[row['check']['exit'],row['emit']['exit']]==expected
    if (specified:=plan.get('first',{}).get(args.side)):
        good &= row['check']['first']==row['emit']['first']==specified
    if row['emit']['exit']==0:
        row['output_sha256']=hashfile(dest)
        if row['check']['exit']==0 and 'trace' in plan:
            row['native']={}
            for opt in ('O0','O2'):
                target=here/opt
                opts=['gcc-14','-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror',
                      '-'+opt,'-fno-builtin-malloc','-fno-builtin-free']
                if args.san:
                    opts.extend(('-fno-pie','-no-pie','-fsanitize=address,undefined',
                                 '-fno-sanitize-recover=all'))
                build=run(here,'build-'+opt,[*opts,dest,trace,
                         '-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',target])
                row['build-'+opt]=build
                if build['exit']:
                    good=False
                    continue
                observations = plan['trace']
                if isinstance(observations, dict):
                    observations = observations.items()
                else:
                    observations = enumerate(observations)
                for fault, expected in observations:
                    label=f'{opt}-{fault}'
                    result=run(here,label,[target],dict(os.environ,P2507_FAIL=str(fault)))
                    observed=' '.join((here/(label+'.stdout')).read_text().split())
                    result['trace']=observed
                    match=(result['exit']==0 and observed==expected and
                           (here/(label+'.stderr')).stat().st_size==0)
                    result['match']=match
                    row['native'][label]=result
                    count['native']+=1
                    count['native_match']+=match
                    good &= match
    else:
        after=dest.stat()
        row['preserved']=dest.read_bytes()==sentinel and before.st_ino==after.st_ino and before.st_mtime_ns==after.st_mtime_ns
        absent=here/'absent.c'
        row['absent_emit']=run(here,'emit-absent',[cc,'--emit-c17-to',absent,src])
        row['absent_preserved']=not absent.exists()
        good &= row['preserved'] and row['absent_preserved']
    row['match']=good
    rows[n]=row
    count['accepted' if row['check']['exit']==0 else 'rejected']+=1
    count['all_match']+=good
    print(n,row['check']['exit'],row['check']['first'],row['emit']['exit'],
          row['emit']['first'],len(row.get('native',{})),good,flush=True)
(out/'matrix.json').write_text(json.dumps(rows,indent=2)+'\n')
(out/'counts.json').write_text(json.dumps(count,indent=2)+'\n')
print(dict(count))
