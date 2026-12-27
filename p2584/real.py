import more,re,subprocess,os
D=re.compile(rb'^(?:.*?):(\d+):(\d+)-(\d+):(\d+): error\((\w+)\)\[([\w-]+)\]: (.*)$',re.M)
def run(b,limit=5,cap=0,mode='some'):
    f=f'/tmp/real_{os.getpid()}.nl'; open(f,'wb').write(b)
    p=subprocess.run([more.NC,'--errors='+mode,'--check',f],capture_output=True)
    if p.returncode!=3: raise SystemExit((p.returncode,p.stderr[-300:],b))
    L=[0]+[i+1 for i,c in enumerate(b) if c==10]; out=[]
    ms=list(D.finditer(p.stderr))
    for i,m in enumerate(ms):
        tail=p.stderr[m.end():ms[i+1].start() if i+1<len(ms) else None]
        out.append(dict(code=m[6].decode(),line=int(m[1]),at=L[int(m[1])-1]+int(m[2])-1,assumed=b'after assuming' in tail,fix=b'fix: ' in tail and dict(kind='x'),tail=tail.decode()))
    return out,b
