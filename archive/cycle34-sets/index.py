"""index.py NEW SEED COUNT [OLD] [--run K] [--ids]: a function tells how its answer stands to the length of a span it was given, and the caller relies on it (#2596, row 12a of the table of summaries).
  callee  find, findr (the place, or the length; by break, by return) | some (Option: a place) | somebad (one too far) | clamp, last, trim, half (a place, if there is any) | clampbad, all (at most the length) | raw (nothing);  through 0 to 2 functions that hand it on, now and then with the two spans exchanged
  use  guarded or not by what the answer needs; read at it, read one before or after it, cut the span there, read in the other span.
Right or wrong comes from a small table of facts: what each callee promises (lt: below the length when there is any element; le: at most the length) against what the use needs. Right programs are also run for lengths 0..9 with the sanitizers."""
import sys,os,re,random,pathlib,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
E='read(element(p, i)) == w'
F={'find':('le',f'loop (i = usize(0)) {{ if (i >= len(p)) {{ break i; }} else {{ unit }}; if ({E}) {{ break i; }} else {{ unit }}; continue(i + usize(1)); }}'),
 'findr':('le',f'loop (i = usize(0)) {{ if (i >= len(p)) {{ return len(p); }} else {{ unit }}; if ({E}) {{ return i; }} else {{ unit }}; continue(i + usize(1)); }}'),
 'some':('some',f'loop (i = usize(0)) {{ if (i >= len(p)) {{ break Option<usize>::None; }} else {{ unit }}; if ({E}) {{ break Option<usize>::Some(i); }} else {{ unit }}; continue(i + usize(1)); }}'),
 'somebad':('somebad',f'loop (i = usize(0)) {{ if (i >= len(p)) {{ break Option<usize>::None; }} else {{ unit }}; if ({E}) {{ break Option<usize>::Some(i + usize(1)); }} else {{ unit }}; continue(i + usize(1)); }}'),
 'clamp':('lt','if (usize(w) < len(p)) { usize(w) } else { usize(0) }'),'clampbad':('le','if (usize(w) <= len(p)) { usize(w) } else { usize(0) }'),
 'last':('lt','if (len(p) == usize(0)) { usize(0) } else { len(p) - usize(1) }'),'trim':('lt','if (len(p) < usize(2)) { usize(0) } else { len(p) - usize(2) }'),
 'all':('le','len(p)'),'half':('lt','len(p) / usize(2)'),'raw':('no','usize(w)')}
def plan(seed):
    r=random.Random(seed*104729+5); f=r.choice(list(F)); d=r.choice((0,0,1,1,2)); sw=r.random()<.25; use=r.choice(('read','read','read','cut','before','after','other')); guard=r.choice(('none','any','lt','lt-other')); via=r.choice(('if','assertless')); return f,d,sw,use,guard
def good(f,d,sw,use,guard):
    fact=F[f][0]; about='q' if sw else 'p'; tgt='q' if use=='other' else 'p'   # the span that the answer speaks of, and the one that is read
    if guard=='lt': known={'p'}
    elif guard=='lt-other': known={'q'}
    else: known=set()
    if f=='all' and known=={about}: return True   # the length is never below itself: the guarded part is never reached
    if f in('some','somebad'): lt=(f=='some' and about==tgt) or tgt in known; le=lt or about==tgt
    else: lt=tgt in known or fact=='lt' and about==tgt and guard=='any'; le=lt or about==tgt and fact in('lt','le')
    return {'read':lt,'other':lt,'cut':le,'after':False,'before':le}[use]
def make(seed):
    f,d,sw,use,guard=plan(seed); ty='Option<usize>' if f.startswith('some') else 'usize'; t=f'fn g0(p: span<read,u8>, q: span<read,u8>, w: u8) -> {ty} {{ {F[f][1]} }}\n'; s=f'fn top(p: span<read,u8>, q: span<read,u8>, w: u8) -> u8 {{\n'
    for i in range(1,d+1): t+=f'fn g{i}(p: span<read,u8>, q: span<read,u8>, w: u8) -> {ty} {{ let r = g{i-1}(p, q, w); r }}\n'
    tg='q' if use=='other' else 'p'; U={'read':f'read(element(p, k))','other':'read(element(q, k))','cut':'let c = subspan(p, usize(0), k); if (len(c) == usize(0)) { u8(1) } else { read(element(c, usize(0))) }','after':'read(element(p, k + usize(1)))','before':'if (k == usize(0)) { u8(2) } else { read(element(p, k - usize(1))) }'}[use]
    if guard=='any': U=f'if (len({tg}) == usize(0)) {{ u8(7) }} else {{ {U} }}'
    if guard in('lt','lt-other'): U=f'if (k < len({"p" if guard=="lt" else "q"})) {{ {U} }} else {{ u8(8) }}'
    call=f'g{d}({"q, p" if sw else "p, q"}, w)'
    s+=f'    match {call} {{ None => {{ u8(9) }}, Some(k) => {{ {U} }}, }}\n}}\n' if f.startswith('some') else f'    let k = {call};\n    {U}\n}}\n'
    return t+s+'export(c) fn go(nonnull p: span<read,u8>, nonnull q: span<read,u8>, w: u8) -> u8 { top(p, q, w) }\n'
def value(seed,P,Q,w):
    f,d,sw,use,guard=plan(seed); p,q=(Q,P) if sw else (P,Q); n=len(p); at=next((i for i,x in enumerate(p) if x==w),None)
    k={'find':n if at is None else at,'findr':n if at is None else at,'some':at,'somebad':None if at is None else at+1,'clamp':w if w<n else 0,'clampbad':w if w<=n else 0,'last':max(n-1,0),'trim':max(n-2,0),'all':n,'half':n//2,'raw':w}[f]
    if k is None: return 9
    T=Q if use=='other' else P
    if guard=='any' and not T: return 7
    if guard in('lt','lt-other') and not k<len(P if guard=='lt' else Q): return 8
    if use=='cut': return 1 if k==0 else P[0]
    if use=='before': return 2 if k==0 else P[k-1]
    return T[k]
def one(a):
    c,s,go=a; g=good(*plan(s))
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(s)); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}')
        ran='-'
        if go and g and R[1]=='ok':
            r=random.Random(s); T=[]
            for a,b in((0,0),(0,3),(3,0),(1,1),(5,2),(2,5),(9,9),(7,8)): P=[r.randrange(6) for _ in range(a)]; Q=[r.randrange(6) for _ in range(b)]; w=r.randrange(6); T.append((P,Q,w,value(s,P,Q,w)))
            (d/'m.c').write_text('#include "l.h"\n#include <stdlib.h>\n#include <string.h>\n#include <stdio.h>\nstatic uint8_t *c(const uint8_t *s,size_t n){uint8_t *p=malloc(n?n:1);if(n)memcpy(p,s,n);return p;}\nint main(void){int bad=0;\n'+''.join(f'{{uint8_t a[]={{{",".join(map(str,P+[0]))}}},b[]={{{",".join(map(str,Q+[0]))}}};uint8_t *p=c(a,{len(P)}),*q=c(b,{len(Q)});int r=go(p,{len(P)},q,{len(Q)},{w});if(r!={v}){{printf("{i}: %d for {v}\\n",r);bad=1;}}free(p);free(q);}}\n' for i,(P,Q,w,v) in enumerate(T))+'return bad;}\n')
            p=subprocess.run('cc -O1 -g -w -fsanitize=address,undefined -fno-sanitize-recover=all -I. l.c m.c -o m && ./m',shell=True,cwd=d,capture_output=True,text=True); ran='right' if p.returncode==0 else 'BAD '+(p.stdout+p.stderr)[:300]
        return s,g,R,ran
if __name__=='__main__':
    A=sys.argv[1:]; ids='--ids' in A; A=[x for x in A if x!='--ids']; K=0
    if '--run' in A: i=A.index('--run'); K=int(A[i+1]); del A[i:i+2]
    C=collections.Counter; L=range(int(A[1]),int(A[1])+int(A[2])); ask=lambda c,k:[*ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),s,bool(k) and i%k==0) for i,s in enumerate(L)])]; N=ask(A[0],K); sh=lambda l:len(l) if ids else [t[0] for t in l[:8]]
    G=[t for t in N if t[1]]; B=[t for t in N if not t[1]]; print('right',len(G),'accepted',sum(t[2]==['ok','ok'] for t in G),'refused with',C(t[2][0] for t in G if t[2][0]!='ok').most_common(5)); w=[t for t in B if 'ok' in t[2]]; print('WRONG ACCEPTED',len(w),'of',len(B),sh(w)); print('check and C differ',sh([t for t in N if (t[2][0]=='ok')!=(t[2][1]=='ok')])); b=[t for t in N if t[3][:3]=='BAD']; print('run',C(t[3][:5] for t in G),sh(b),[] if ids else [t[3] for t in b[:2]])
    if not ids: print('right, refused, by callee, calls and use',C((plan(t[0])[0],plan(t[0])[1],plan(t[0])[3]) for t in G if t[2][0]!='ok').most_common(8))
    if len(A)>3: O=ask(A[3],0); l=[t for t,o in zip(N,O) if t[1] and any(x=='ok'!=y for x,y in zip(o[2],t[2]))]; print('LOST',len(l),sh(l),'gained',sum(t[1] and t[2]==['ok','ok']!=o[2] for t,o in zip(N,O)))
