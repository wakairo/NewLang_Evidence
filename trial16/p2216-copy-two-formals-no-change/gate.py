from pathlib import Path
import subprocess as sp, json, hashlib, sys, os, time
p=Path(__file__).resolve().parent
b=p/sys.argv[1]; out=p/'raw'/sys.argv[2]
out.mkdir()
cli=b/'newlangc'
def run(t,*cmd):
    t.with_suffix(".command").write_text(json.dumps(list(map(str,cmd)))+'\n')
    o=sp.run(cmd,capture_output=True)
    t.with_suffix('.stdout').write_bytes(o.stdout)
    t.with_suffix('.stderr').write_bytes(o.stderr)
    t.with_suffix('.status').write_text(str(o.returncode)+'\n')
    return o
oracle=json.loads((p/'first/oracle.json').read_text())
responses={}
for n in sorted(oracle,key=lambda x:(x!='formal0-same-mode-tail',x)):
    row=oracle[n]
    src=p/'first'/(n+'.nl')
    assert hashlib.sha256(src.read_bytes()).hexdigest()==row['sha256']
    d=out/n
    d.mkdir()
    a=d/'named'
    a.mkdir()
    before=a/'keep.c'; absent=a/'new.c'
    keep=b'/* saved original */\n'
    before.write_bytes(keep)
    def state():
        s=before.stat()
        return [s.st_ino,s.st_ctime_ns,s.st_mtime_ns,before.read_bytes().hex()]
    start=state()
    status=[]
    for m,args in [('check',['--check']),('c17',[]),('existing',['--emit-c17-to',before]),('absent',['--emit-c17-to',absent])]:
        r=run(d/m,cli,*args,src)
        status.append(r.returncode)
        if r.returncode:
            assert not r.stdout and start==state() and not absent.exists() and list(a.iterdir())==[before],n
        if m=='c17': code=r.stdout
    ok=(status==[0]*4)
    if ok:
        assert code and before.read_bytes()==code==absent.read_bytes()
        proof=run(d/'owned',b/'p2155_owned',src)
        status+=[proof.returncode]
    details=proof.stdout.decode().strip() if ok else (d/'check.stderr').read_text().strip() or (d/'c17.stderr').read_text().strip()
    responses[n]=[status,details,start,state(),absent.exists()]
    print(n,status,details.replace('\n',' / ')[:350])
    (out/'results.json').write_text(json.dumps(responses,indent=2)+'\n')
