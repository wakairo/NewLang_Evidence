import sys,subprocess,re,copy
import fuzz75 as F
N,code=sys.argv[1:3]; seeds=[int(x) for x in sys.argv[3:]]
def diag(p,d):
    try: k=F.oracle(p,d)
    except Exception: return None
    if k or k is None: return None
    try: src=F.emit(p,d,{})
    except Exception: return None
    q=subprocess.run([N,'--check','/dev/stdin'],input=src.encode(),capture_output=True); m=re.search(rb'error\((\w+)\)\[([^\]]+)\]',q.stderr)
    return (m[2].decode()+':'+m[1].decode() if m else 'ok'),src,q.stderr
def cands(p):
    for i in range(len(p)):
        yield p[:i]+p[i+1:]
        s=p[i]
        if s[0]=='if':
            yield p[:i]+s[2]+p[i+1:]; yield p[:i]+s[3]+p[i+1:]
            for c in cands(s[2]): yield p[:i]+[s[:2]+(c,s[3])]+p[i+1:]
            for c in cands(s[3]): yield p[:i]+[s[:3]+(c,)]+p[i+1:]
        if s[0]=='alloc':
            for c in cands(s[2]): yield p[:i]+[s[:2]+(c,)]+p[i+1:]
        if s[0]=='mins' and s[5]!=0: yield p[:i]+[s[:5]+(0,)]+p[i+1:]
for sd in seeds:
    p,d=F.make(sd); r=diag(p,d)
    if not r or r[0]!=code: print(sd,'no',r and r[0]); continue
    go=True
    while go:
        go=False
        for c in cands(p):
            r=diag(c,d)
            if r and r[0]==code: p=c; go=True; break
    r=diag(p,d); open(f'/tmp/s/min{sd}.nl','w').write(r[1]); print(sd,p,d[2],r[2].decode()[:160].strip())
