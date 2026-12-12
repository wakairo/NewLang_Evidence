import os,sys,json,hashlib,subprocess as sp
from pathlib import Path
p=Path(__file__).resolve().parent
b=p/sys.argv[1]; out=p/sys.argv[2]/'measure'
out.mkdir(parents=True)
def sha(bs): return hashlib.sha256(bs).hexdigest()
cases=json.loads((p/'first/oracle.json').read_text())
result={}
for row in cases:
    name=row['name'];d=out/name;d.mkdir()
    s=p/('first/'+name+'.nl')
    assert sha(s.read_bytes())==row['sha256']
    compiler=b/'newlangc'
    dest=d/'output.c'; missing=d/'absent.c';dest.write_bytes(b'ORIGINAL\n');before=dest.stat()
    stats={}
    for label,args in [('check',[compiler,'--check']),('owned',[b/'p718_public_probe']),('stdout',[compiler]),('named',[compiler,'--emit-c17-to',dest]),('new',[compiler,'--emit-c17-to',missing])]:
        if label=='owned' and 'reject' in row:continue
        cmd=list(map(str,[*args,s]))
        r=sp.run(cmd,capture_output=True)
        (d/(label+'.stdout')).write_bytes(r.stdout)
        (d/(label+'.stderr')).write_bytes(r.stderr)
        stats[label]=dict(code=r.returncode,cmd=cmd,stdout=len(r.stdout),digest=sha(r.stdout),stderr=r.stderr.decode())
    after=dest.stat()
    std=(d/'stdout.stdout').read_bytes()
    if stats['stdout']['code']:
        assert not std and dest.read_bytes()==b'ORIGINAL\n' and not missing.exists() and before.st_ino==after.st_ino and before.st_mtime_ns==after.st_mtime_ns
    else:assert std and dest.read_bytes()==missing.read_bytes()==std
    for lab in ['named','new']:assert not stats[lab]['stdout'] and stats[lab]['code']==stats['stdout']['code']
    result[name]=stats
    print(name,[(k,v['code']) for k,v in stats.items()], stats['stdout']['stderr'].splitlines()[:1],flush=True)
(out/'results.json').write_text(json.dumps(result,indent=2)+'\n')
