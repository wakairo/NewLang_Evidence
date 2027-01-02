"""2つの版で合否が違う（既定：前は受理、後は断る）プログラムを縮める。usage: shrink35.py 前 後 x.nl [前の終了 後の終了]
文（; か } で終わる、かっこの釣り合った並び）を消し、if と match を片方の腕に替えて、違いが残るかを見る。"""
import sys,subprocess,tempfile,re
A,B,F=sys.argv[1:4]; W=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,3); d=tempfile.mkdtemp()
def ok(t):
    open(d+'/x.nl','w').write(t); r=lambda k:subprocess.run([k,'--check',d+'/x.nl'],capture_output=True,text=True)
    b=r(B)
    if b.returncode!=W[1] or 'INTERNAL' in b.stderr: return False
    return r(A).returncode==W[0]
def close(t,i):
    k=0
    for j in range(i,len(t)):
        k+=(t[j] in '{(')-(t[j] in '})')
        if not k: return j+1
    return None
def cands(t):
    starts=[0]+[m.end() for m in re.finditer(r'[;{}] ?|\n',t)]
    for s in starts:
        k=0
        for j in range(s,len(t)):
            if t[j] in '{(': k+=1
            elif t[j] in '})':
                k-=1
                if k<0: break
                if k==0 and t[j]=='}': yield s,j+1,''
            elif t[j]==';' and k==0: yield s,j+1,''; 
    for m in re.finditer(r'if \(',t):
        e=close(t,m.end()-1); a=t.find('{',e)
        if a<0: continue
        b=close(t,a); 
        if b and t[b:b+7]==' else {': c=close(t,b+6); yield m.start(),c,t[a:b]; yield m.start(),c,t[b+6:c]
t=open(F).read(); assert ok(t)
ch=True
while ch:
    ch=False
    for s,e,r in sorted(set(cands(t)),key=lambda x:x[0]-x[1]):
        u=t[:s]+r+t[e:]
        if len(u)<len(t) and ok(u): t=u; ch=True; break
print(t)
