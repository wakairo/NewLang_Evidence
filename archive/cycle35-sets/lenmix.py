"""lenmix.py NEW SEED COUNT [OLD]: numbers, lengths and byte through calls (#2596, row 12a), where the name of a span and the span itself come apart.
The callee builds its answer from a span that was chosen, cut, counted down by a loop, or hidden by a second `let` of the name; it leaves early; the caller uses the answer as a place, a length or a place less one, in the same span, the other one, a cut or a HeapArray's span. Nothing here says by a table what is right: every accepted program is run for 81 pairs of small inputs under the sanitizers, so a program that is accepted and reads outside is a WRONG ACCEPTANCE. With OLD: what OLD takes and NEW refuses is LOST."""
import sys,os,re,random,pathlib,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
def callee(r):
    src=r.choice(['p','p','q','subspan(p, usize(0), if (usize(w) < len(p)) { usize(w) } else { len(p) })','subspan(q, usize(0), len(q) / usize(2))','subspan(p, len(p) / usize(2), len(p) - len(p) / usize(2))','subspan(p, usize(0), len(p))','subspan(p, usize(0), if (len(p) == usize(0)) { usize(0) } else { len(p) - usize(1) })','subspan(q, usize(0), if (len(p) < len(q)) { len(p) } else { len(q) })'])
    pre=r.choice(['','','if (len(p) == usize(0)) { return usize(0); } else { unit }; ','if (w == u8(0)) { return len(q); } else { unit }; ','if (w == u8(0)) { return len(p); } else { unit }; ','if (len(q) == usize(0)) { return usize(0); } else { unit }; '])
    post=r.choice(['len(s)','if (len(s) == usize(0)) { usize(0) } else { len(s) - usize(1) }','if (usize(w) < len(s)) { usize(w) } else { usize(0) }','len(s) / usize(2)',
      'loop (i = usize(0)) { if (i >= len(s)) { break i; } else { unit }; if (read(element(s, i)) == w) { break i; } else { unit }; continue(i + usize(1)); }',
      'loop (i = usize(0)) { if (i >= len(s)) { return usize(0); } else { unit }; if (read(element(s, i)) == w) { return i; } else { unit }; continue(i + usize(1)); }',
      'loop (n = len(s)) { if (n == usize(0)) { break n; } else { unit }; if (read(element(s, n - usize(1))) == w) { break n - usize(1); } else { unit }; continue(n - usize(1)); }',
      'loop (i = usize(0), o = len(s)) { if (i >= len(s)) { break o; } else { unit }; if (read(element(s, i)) == w) { continue(i + usize(1), i); } else { unit }; continue(i + usize(1), o); }',
      '{ let p = q; if (len(p) < len(s)) { len(p) } else { len(s) } }'])
    return f'{pre}let s = {src}; {post}'
def make(seed):
    r=random.Random(seed*7919+3); t=f'fn f(p: span<read,u8>, q: span<read,u8>, w: u8) -> usize {{ {callee(r)} }}\n'; name='f'
    if r.random()<.35: t+=f'fn g(p: span<read,u8>, q: span<read,u8>, w: u8) -> usize {{ {r.choice(["f(p, q, w)","f(q, p, w)","if (w == u8(1)) { f(p, q, w) } else { f(q, p, w) }","if (w == u8(1)) { return len(p); } else { unit }; f(p, q, w)"])} }}\n'; name='g'
    by=r.random()<.3
    if by: t+='fn b(x: u8, k: usize) -> byte { if (k == usize(0)) { return byte(x); } else { unit }; byte(x) }\n'
    a=r.choice(['p, q','p, q','q, p','p, p','c, q','p, c']); T=r.choice(['p','p','p','q','c']); G=r.choice(['','ne','ne','both','lt'])
    use=r.choice([f'read(element({T}, k))']*3+[f'len(subspan({T}, usize(0), k))',f'len(subspan({T}, k, len({T}) - k))',f'if (k == usize(0)) {{ usize(0) }} else {{ usize(read(element({T}, k - usize(1)))) }}'])
    if use.startswith('read'): use=f'usize({use})'
    if by: use='{ let z = b(w, k); '+use+' }'
    use={'':use,'ne':f'if (len({T}) == usize(0)) {{ usize(77) }} else {{ {use} }}','both':f'if (len(p) == usize(0) || len(q) == usize(0)) {{ usize(77) }} else {{ {use} }}','lt':f'if (k >= len({T})) {{ usize(77) }} else {{ {use} }}'}[G]
    return t+f'export(c) fn go(nonnull p: span<read,u8>, nonnull q: span<read,u8>, w: u8) -> usize {{ let c = subspan(p, len(p) / usize(2), len(p) - len(p) / usize(2)); let k = {name}({a}, w); {use} }}\n'
H='''#include "l.h"
#include <stdlib.h>
#include <stdio.h>
int main(void){size_t h=0;for(int n=0;n<5;n++)for(int m=0;m<5;m++)for(int w=0;w<5;w++){uint8_t*a=malloc(n?n:1),*b=malloc(m?m:1);for(int i=0;i<n;i++)a[i]=(i*2+1)%5;for(int i=0;i<m;i++)b[i]=(i*3)%5;uint8_t*x=n?a:a+1,*y=m?b:b+1;h=h*31+go(x,n,y,m,w);free(a);free(b);}printf("%zu",h);}
'''
def one(s):
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(s)); R=[]
        for c in C:
            p=subprocess.run([c,'--check','a.nl'],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode==3 else f'exit {p.returncode}')
        ran='-'
        if R[0]=='ok':
            (d/'m.c').write_text(H); p=subprocess.run([C[0],'--emit-c-library','l','a.nl'],cwd=d,capture_output=True,text=True)
            if p.returncode: ran=f'no C {p.returncode}'
            else: p=subprocess.run('cc -O1 -g -w -fsanitize=address,undefined -fno-sanitize-recover=all l.c m.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); ran='ran' if p.returncode==0 else 'BAD '+p.stderr[:300]
        return s,R,ran
if __name__=='__main__':
    C=[os.path.abspath(x) for x in [sys.argv[1],*sys.argv[4:]]]; N=[*ThreadPoolExecutor(4).map(one,range(int(sys.argv[2]),int(sys.argv[2])+int(sys.argv[3])))]; c=collections.Counter
    print('programs',len(N),'accepted',sum(t[1][0]=='ok' for t in N),'refused with',c(t[1][0] for t in N if t[1][0]!='ok').most_common(6)); b=[t for t in N if t[2][:3]=='BAD']; print('run',c(t[2][:5] for t in N),'WRONG ACCEPTED',len(b),[(t[0],t[2]) for t in b[:3]])
    if len(C)>1: print('LOST',[(t[0],t[1]) for t in N if t[1][1]=='ok'!=t[1][0]][:5],'gained',[t[0] for t in N if t[1][0]=='ok'!=t[1][1]][:8],'another diagnosis',sum(t[1][0]!=t[1][1] for t in N))
