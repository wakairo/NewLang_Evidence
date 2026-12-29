"""Use published inputs and assertions through both CLI entries and GCC C17."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest
import json
import os
from pathlib import Path
import re
from tempfile import TemporaryFile
from time import monotonic
import subprocess
import signal
import select

cli = argparse.ArgumentParser()
cli.add_argument('compiler', type=Path)
cli.add_argument('archive', type=Path)
cli.add_argument('s30', type=Path)
cli.add_argument('out', type=Path)
cli.add_argument('--focus', action='store_true')
cli.add_argument('--entries-only', action='store_true')
arg = cli.parse_args()
compiler=arg.compiler.resolve(strict=True)
archive=arg.archive.resolve(strict=True)
out=arg.out.resolve()
out.mkdir()
diag=re.compile(r'(?m)^(.*?:\d+:\d+(?:-[\d:]+)?): (note|warning|error)(?:\(\w+\))?\[([A-Z0-9-]+)\]')

def run(work, name, cmd, timeout=150):
    started=monotonic()
    with TemporaryFile(dir=work) as stdout, TemporaryFile(dir=work) as stderr:
        proc=subprocess.Popen(cmd,cwd=work,stdout=stdout,stderr=stderr,start_new_session=True)
        fd=os.pidfd_open(proc.pid)
        try:
            ready,_,_=select.select([fd],[],[],timeout)
            if not ready:
                try:
                    os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:
                    pass
            _, status, usage=os.wait4(proc.pid,0)
        finally:
            os.close(fd)
        rc=os.waitstatus_to_exitcode(status)
        proc.returncode=rc
        stdout.seek(0);stderr.seek(0)
        output=stdout.read(); errors=stderr.read()
    (work/(name+'.stdout')).write_bytes(output)
    (work/(name+'.stderr')).write_bytes(errors)
    diagnostics=[{'at':Path(x[0]).name,'severity':x[1],'code':x[2]} for x in
                 diag.findall(errors.decode('utf-8','replace'))]
    return {'exit':rc,'timeout':not ready,'wall_s':round(monotonic()-started,6),
            'cpu_s':round(usage.ru_utime+usage.ru_stime,6),'max_rss_kib':usage.ru_maxrss,
            'first':next(iter(diagnostics),None),
            'first_error':next((d for d in diagnostics if d['severity']=='error'),None)}

def digest(path):
    with path.open('rb') as f:
        return file_digest(f,'sha256').hexdigest()

def measure(item):
    name, plan=item
    path=arg.s30.resolve() if name=='S30' else archive/plan['file']
    work=out/name
    work.mkdir()
    dest=work/'out.c'
    sentinel=b'track-f prior output sentinel\n'
    dest.write_bytes(sentinel)
    before=dest.stat()
    result={'kind':plan['kind'],'source_sha256':digest(path)}
    result['check']=run(work,'check',[compiler,'--check',path])
    result['emit']=run(work,'emit',[compiler,'--emit-c17-to',dest,path])
    if result['emit']['exit']:
        after=dest.stat()
        result['preserved']=(dest.read_bytes()==sentinel and
                             before.st_ino==after.st_ino and before.st_mtime_ns==after.st_mtime_ns)
        if name=='B19':
            new=work/'missing.c'
            result['emit-absent']=run(work,'emit-absent',[compiler,'--emit-c17-to',new,path])
            result['missing_preserved']=not new.exists()
    elif not arg.entries_only and plan['kind']!='bad':
        result['generated_sha256']=digest(dest)
        result['native']={}
        profiles=[('O2',False)] if name not in {'G07','V07','S30'} else [
                   ('O0',False),('O2',False),('O0',True),('O2',True)]
        for opt,san in profiles:
            key=opt+('-san' if san else '')
            binary=work/('native-'+key)
            native=result['native'][key]={}
            flags=['-fsanitize=address,undefined','-fno-sanitize-recover=all','-g','-fno-pie','-no-pie'] if san else []
            link=['-Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=aligned_alloc,--wrap=free']
            native['build']=run(work,'build-'+key,['gcc-14','-std=c17','-pedantic-errors',
                '-'+opt,*flags,dest,archive/'tools/count_alloc.c',*link,'-o',binary])
            if native['build']['exit']==0:
                native['run']=run(work,'run-'+key,[binary],30)
                stderr=(work/('run-'+key+'.stderr')).read_text()
                trace=re.search(r'ALLOC=(\d+) FREE=(\d+)',stderr)
                native['alloc_free']=[int(x) for x in trace.groups()] if trace else None
                native['matches']=(native['run']['exit']==0 and native['alloc_free']==
                    [plan['alloc'],plan['free']] and 'runtime error' not in stderr and 'ERROR: AddressSanitizer' not in stderr)
    print(name,result['check']['exit'],result['emit']['exit'],
          [(k,v.get('alloc_free'),v.get('matches')) for k,v in result.get('native',{}).items()],flush=True)
    return name,result

expected=json.loads((archive/'expected.json').read_text())
expected['S30']={'kind':'good','alloc':3,'free':3}
if arg.focus:
    expected={k:v for k,v in expected.items() if k in {'G07','V07','B19','S30'}}
with ThreadPoolExecutor(2 if not arg.focus else 1) as pool:
    results=dict(pool.map(measure,expected.items()))
(out/'matrix.json').write_text(json.dumps(results,indent=2)+'\n')
