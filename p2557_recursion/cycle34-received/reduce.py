"""reduce.py FILE COMPILER OUT: keep `--check` accepting and the C refusing."""
import sys,subprocess,tempfile,re
from concurrent.futures import ThreadPoolExecutor
t=open(sys.argv[1]).read(); N=sys.argv[2]; WANT=sys.argv[4] if len(sys.argv)>4 else None
def bad(t):
    with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
        open(d+'/x.nl','w').write(t)
        a=subprocess.run([N,'--check',d+'/x.nl'],capture_output=True,text=True)
        if WANT: return '['+WANT+']' in a.stderr
        return a.returncode==0 and subprocess.run([N,'--emit-c-library',d+'/o',d+'/x.nl'],capture_output=True).returncode!=0
def close(t,i):
    d=0
    for j in range(i,len(t)):
        if t[j] in '{(': d+=1
        elif t[j] in '})':
            d-=1
            if d==0: return j
    return -1
def cands(t,s):
    for m in re.finditer(r'if \(',t[s:]):
        i=s+m.start(); c=close(t,i+3); a=t.find('{',c); b=close(t,a); e=t.find('{',b)
        if t[b+1:e].strip()=='else':
            f=close(t,e); yield t[:i]+t[a:b+1]+t[f+1:]; yield t[:i]+t[e:f+1]+t[f+1:]; yield t[:i+4]+'d'+t[c:]; yield t[:i+4]+'false'+t[c:]
    for m in re.finditer(r'match [^{]*\{',t[s:]):
        i=s+m.start(); e=close(t,s+m.end()-1)
        for a in re.finditer(r'=> \{',t[i:e]): j=i+a.end()-1; yield t[:i]+t[j:close(t,j)+1]+t[e+1:]
    for i in range(s,len(t)):
        if t[i]=='{':
            e=close(t,i); yield t[:i]+t[i+1:e].strip()+t[e+1:]
            for r in ('{ u8(1) }','{ Cabinet::Vacant }','{ unit }','{ shut(a) }'):
                if t[i:e+1]!=r and e-i>=len(r): yield t[:i]+r+t[e+1:]
        if i and t[i-2:i] in('; ','{ '):
            d=0
            for j in range(i,len(t)):
                if t[j] in '{(': d+=1
                elif t[j] in '})':
                    d-=1
                    if d<0: break
                elif t[j]==';' and d==0: yield t[:i]+t[j+2:]; break
start=lambda t: min([x for x in (t.find('fn cut'),t.find('fn go')) if x>=0])
while True:
    L=sorted({c for c in cands(t,start(t)) if len(c)<len(t) or (len(c)==len(t) and c<t)},key=len); hit=None
    with ThreadPoolExecutor(4) as p:
        for k in range(0,len(L),16):
            for c,r in zip(L[k:k+16],p.map(bad,L[k:k+16])):
                if r: hit=c; break
            if hit: break
    if not hit: break
    t=hit
open(sys.argv[3],'w').write(t); print(t[start(t):])
