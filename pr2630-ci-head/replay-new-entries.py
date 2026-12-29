"""Observe each newly registered input via CHECK, stdout and named C17."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

p=argparse.ArgumentParser()
p.add_argument('checkout',type=Path)
p.add_argument('compiler',type=Path)
p.add_argument('inventory',type=Path)
p.add_argument('out',type=Path)
a=p.parse_args()
root=a.checkout.resolve(strict=True)
compiler=a.compiler.resolve(strict=True)
out=a.out.resolve()
out.mkdir()
rows=json.loads(a.inventory.read_text())['new_entries']
error=re.compile(rb'(?m)^.*?\berror(?:\([^)]*\))?\[([A-Z0-9-]+)\]')
def execute(path,label,args,work):
    prog=subprocess.run(args,cwd=work,capture_output=True,timeout=60)
    (path/f'{label}.stdout').write_bytes(prog.stdout)
    (path/f'{label}.stderr').write_bytes(prog.stderr)
    match=error.search(prog.stderr)
    return {'exit':prog.returncode,'first_error':match[1].decode() if match else '-'}
outputs={}
for path,want in rows.items():
    target=root/path
    assert sha256(target.read_bytes()).hexdigest()==want['sha256']
    work=out/target.stem
    work.mkdir()
    c=work/'out.c'
    sentinel=b'Track F named output sentinel\n'
    c.write_bytes(sentinel)
    old=c.stat()
    row={
        'check':execute(work,'check',[compiler,'--check',target],root),
        'stdout':execute(work,'emit-stdout',[compiler,target],root),
        'named':execute(work,'emit-named',[compiler,'--emit-c17-to',c,target],root),
    }
    ref={'exit':want['exit'],'first_error':want['first_error']}
    assert all(row[k]==ref for k in ('check','stdout','named')),(path,want,row)
    if want['exit']:
        final=c.stat()
        row['preserved_existing']=c.read_bytes()==sentinel and final.st_ino==old.st_ino and final.st_mtime_ns==old.st_mtime_ns
        absent=work/'not-created.c'
        denied=execute(work,'emit-absent',[compiler,'--emit-c17-to',absent,target],root)
        row['preserved_absent']=not absent.exists() and denied==ref
        row['empty_stdout']=not (work/'emit-stdout.stdout').stat().st_size
        assert row['preserved_existing'] and row['preserved_absent'] and row['empty_stdout'],(path,row)
    else:
        assert c.read_bytes()!=(sentinel)
        row['native']={}
        for flag in ('-O0','-O2'):
            bin=work/f'native{flag}'
            built=execute(work,'build'+flag,
                          ['gcc-14','-std=c17','-Wall','-Wextra','-Wpedantic','-Werror',flag,c,'-o',bin],root)
            assert built['exit']==0,(path,flag,built)
            actual=execute(work,'run'+flag,[bin],root)
            assert actual['exit']==0,(path,flag,actual)
            row['native'][flag]=actual
    outputs[path]=row
    print(path,row['stdout'],row.get('native',{}),flush=True)
(out/'observations.json').write_text(json.dumps(outputs,indent=2)+'\n')
