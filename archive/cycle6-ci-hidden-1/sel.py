import json,glob,random,re,subprocess,tarfile,sys
from pathlib import Path
T=Path('/tmp/hf/tree'); 
if not T.exists():
    T.mkdir(); subprocess.run('git -C /tmp/t61 archive HEAD | tar x -C /tmp/hf/tree',shell=True,check=True)
R=[json.loads(l) for f in sorted(glob.glob('/tmp/hf/w*/log-*')) for l in open(f)]
R=[r for r in R if r['n']>0]
def conv(r,i,L,j):
    "whole statement text around line j: (first line, last line, new text)"
    for k in range(j,max(-1,j-8),-1):
        for m in reversed(list(re.finditer(r'\bif \(|\bwhile \(|\breturn |(?<![=!<>])= ',L[k]))):
            if k==j and False: continue
            t='\n'.join(L[k:k+16]); s=m.end(); d=0
            paren=m[0].endswith('(')
            for e in range(s,len(t)):
                c=t[e]
                if c in '([{': d+=1
                elif c in ')]}':
                    if d==0: break
                    d-=1
                elif c in ';,' and d==0: break
            else: continue
            if paren and t[e]!=')' or not paren and t[e]!=';': continue
            old=t[s:e]; last=k+t[:e].count('\n')
            if last<j or '{' in old: continue
            M=L[k:last+1]; M[j-k]=r['new']; t2='\n'.join(M); 
            if t2[:s]!=t[:s]: continue
            tail=t[e:].split('\n')[0]
            if not t2.endswith(tail): continue
            nw=t2[s:len(t2)-len(tail)]
            if nw==old: continue
            return k,last,t[:s]+f'chf({i}) ? ({nw}) : ({old})'+tail
def loc(r):
    L=(T/'src'/r['file']); 
    if not L.exists(): return
    L=L.read_text().split('\n'); c=[j for j,l in enumerate(L) if l==r['old']]
    if not c: return
    base=Path('/tmp/int/src',r['file']).read_text().split('\n'); j0=r['line']-1
    # same neighbours
    c=[j for j in c if L[max(0,j-2):j+3]==base[max(0,j0-2):j0+3]]
    return c[0] if len(c)==1 else None
rd=lambda r:(T/'src'/r['file']).read_text().split('\n')
ok=[r for r in R if loc(r) is not None and conv(r,1,rd(r),loc(r))]; ok=list({(r['file'],r['line']):r for r in ok}.values()); print('pool',len(R),'usable',len(ok))
big=lambda r:max(r['kind'],key=r['kind'].get)
S=random.Random(4242); pick=[]
for k,m in(('fa',4),('other_code',6),('false_reject',5),('crash',4),('diagnostic',2)):
    c=[r for r in ok if r not in pick and (r['kind']['false_accept'] if k=='fa' else big(r)==k)]
    s=[r for r in c if r['n']<=25] or c; S.shuffle(s); pick+=s[:m]
pick=pick[:20]
files={}
for i,r in enumerate(pick,1):
    p=T/'src'/r['file']; files.setdefault(p,[]).append((conv(r,i,rd(r),loc(r)),r)); r['id']=i
    print(i,r['file'],r['line'],r['n'],{a:b for a,b in r['kind'].items() if b},r['new'].strip()[:90])
H='''#ifndef CHF
#define CHF
extern char *getenv(const char *);
extern int atoi(const char *);
static inline int chf(int n) { static int s = -2; if (s == -2) { const char *v = getenv("CHF"); s = v ? atoi(v) : -1; } return s == n; }
#endif
'''
for p,E in files.items():
    L=p.read_text().split('\n'); E.sort(key=lambda x:-x[0][0]); prev=10**9
    for (k,l,t),r in E:
        assert l<prev; prev=k; L[k:l+1]=t.split('\n')
    p.write_text(H+'\n'.join(L))
json.dump(pick,open('/tmp/hf/pick.json','w'),indent=1,ensure_ascii=False)
