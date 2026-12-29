"""Run frozen Track F oracles against locally built compilers and save raw outputs."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('compiler',type=Path)
parser.add_argument('witness',type=Path)
parser.add_argument('output',type=Path)
parser.add_argument('trace',type=Path)
parser.add_argument('group',choices=['ownership','domain','baseline'])
parser.add_argument('--sanitize',action='store_true')
params=parser.parse_args()
binary=params.compiler.resolve(strict=True)
witness=params.witness.resolve(strict=True)
out=params.output.resolve()
trace=params.trace.resolve(strict=True)
out.mkdir()
sentinel=b'track f named output must not change\n'
regex=re.compile(r'^.*error(?:\([^)]*\))?\[([A-Z0-9-]+)\].*$',re.M)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def observe(label, argv, directory, env=None):
    before=time.monotonic()
    process=subprocess.run(argv,cwd=directory,env=env,capture_output=True,timeout=60)
    elapsed=round(time.monotonic()-before,6)
    for attr in ('stdout','stderr'):
        (directory/f'{label}.{attr}').write_bytes(getattr(process,attr))
    match=regex.search(process.stderr.decode('utf8','replace'))
    return {'argv':list(map(str,argv)), 'exit':process.returncode,'wall_s':elapsed,
            'first':match.group(1) if match else None,'stdout_sha256':sha(process.stdout),
            'stderr_sha256':sha(process.stderr)}

rows={}
summary=Counter()
oracle=json.loads((witness/'oracle.json').read_text())
for relative,expected in oracle.items():
    group=expected['version']
    if params.group not in (group,'baseline') or params.group=='baseline' and (
            group!='domain' or expected.get('baseline_diagnostic') in (None,'skip')):
        continue
    src=witness/relative
    directory=out/src.stem
    directory.mkdir()
    dest=directory/'out.c'
    dest.write_bytes(sentinel)
    old=dest.stat()
    row={'input':relative,'input_sha256':sha(src.read_bytes()),'oracle':expected}
    rows[src.stem]=row
    for name,args in [('check',['--check']),('emit',['--emit-c17-to',dest]),('audit',['--audit-summaries'])]:
        row[name]=observe(name,[binary,*args,src],directory)
    reject=expected['baseline_diagnostic'] if params.group=='baseline' else expected['diagnostic']
    has_error=row['emit']['exit']!=0
    if has_error:
        after=dest.stat()
        row['preserved']=dest.read_bytes()==sentinel and after.st_ino==old.st_ino and after.st_mtime_ns==old.st_mtime_ns
        missing=directory/'missing.c'
        row['emit_absent']=observe('emit-absent',[binary,'--emit-c17-to',missing,src],directory)
        row['absent_preserved']=not missing.exists()
    if reject:
        row['as_expected']=all(row[n]['exit']==3 and row[n]['first']==reject for n in ('check','emit')) and (
            row.get('preserved',False) and row.get('absent_preserved',False))
    else:
        row['as_expected']=row['check']['exit']==row['emit']['exit']==0
    if not has_error and row['check']['exit']==0 and row['as_expected'] and not reject:
        row['generated_sha256']=sha(dest.read_bytes())
        row['native']={}
        for opt in ['O0','O2']:
            program=directory/('program-'+opt)
            flags=['-std=c17','-pedantic-errors','-Wall','-Wextra','-Werror','-'+opt]
            if params.sanitize:
                flags+=['-fno-pie','-no-pie','-fsanitize=address,undefined','-fno-sanitize-recover=all']
            label='host-'+opt
            row[label]=observe(label,['gcc-14',*flags,dest,trace,'-Wl,--wrap=malloc,--wrap=calloc,--wrap=free','-o',program],directory)
            if row[label]['exit']:
                row['as_expected']=False
                continue
            for i,prediction in enumerate(expected['trace']):
                label=f'native-{opt}-{i}'
                row['native'][label]=run=observe(label,[program],directory,dict(os.environ,P2507_FAIL=str(i)))
                run['actual_trace']=' '.join((directory/f'{label}.stdout').read_text().split())
                run['match']=run['exit']==0 and run['actual_trace']==prediction and (directory/f'{label}.stderr').stat().st_size==0
                row['as_expected'] &= run['match']
                summary['native']+=1
                summary['matching_native']+=run['match']
    summary['inputs']+=1
    summary['matching_inputs']+=row['as_expected']
    print(src.name,row['check']['exit'],row['check']['first'],row['emit']['exit'],row['emit']['first'],
          row['audit']['exit'],row.get('preserved'),len(row.get('native',{})),row['as_expected'],flush=True)
(out/'matrix.json').write_text(json.dumps(rows,indent=2)+'\n')
(out/'totals.json').write_text(json.dumps(summary,indent=2)+'\n')
print(dict(summary))
