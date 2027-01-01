"""mix.py NEW SEED COUNT [OLD] [--run K] [--save FILE.tsv] [--list FILE.tsv] [--ids]: random programs for §18.1e and the exits (#2678): an owner goes through 1 to 4 choices, one after another.
Each choice: join if | tag | alloc | return (in a function) | break | carry; arms from arms.py (pass, change, rebuild, remake, slot, dom, make); the condition c, a fact about n, or both; in place or in a function; the first one may choose between two owners. In the end the owner is closed, read, or its content is an index.
About a third is wrong by one fault in one choice. Every second seed is a HeapArray program, and its ptr twin is the seed before it, so `heap passes, ptr does not` can be counted.
--list writes name, kind, fault, SHA-256 and nothing else. --ids prints names of lost ones only as numbers (for the set that is not published). The seed of that set is never written here."""
import sys,os,re,random,hashlib,pathlib,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
import arms as A; W,M=A.W,A.M
PLAIN=bool(os.environ.get('PLAIN'))   # no choice at all, only the first arm: every right one must pass and run right, every wrong one must fall for its real reason; it shows that the texts are what they say
CON=(('c',lambda c,n:bool(c)),('probe(n)',lambda c,n:n%2==0),('n < usize(3)',lambda c,n:n<3),('if (c) { probe(n) } else { n > usize(4) }',lambda c,n:n%2==0 if c else n>4))
def plan(seed):
    r=random.Random(seed//2*7919+13); kind='ptr' if seed%2==0 else 'heap'; twin=r.random()<.4; ops=('pass','change','rebuild','make') if twin else A.OPS; k=r.choice((1,1,2,2,3,4)); S=[]
    for i in range(k):
        j=r.choice(('if','tag','alloc','return','break') if twin else ('if','tag','alloc','return','break','carry')); two=i==0 and r.random()<.35; a,b=r.choice(ops),r.choice(ops)
        if j=='carry' and a=='make': a='change'
        S.append([j,two,a,b,r.randrange(len(CON)),'fn' if j=='return' or r.random()<.4 else 'here',r.randrange(8),r.randrange(8)])
    after=r.choice(('close','read','index')); W1=lambda o:o in('change','remake','slot','dom')
    if after=='index' and not(S[-1][0]!='carry' and W1(S[-1][2]) and W1(S[-1][3])): after='read'
    f=None
    if r.random()<.34:
        i=r.randrange(k); s=S[i]; L=['forget','twice','before']
        if s[0]=='carry': L=['before']
        elif s[1]: L+=['mix-mem','mix-dom'] if not twin else []
        elif not twin and i==i: L+=['stale-root','live-dom']
        if after=='index': L+=['range']*3
        f=r.choice(L)
        if f=='range': i=k-1; S[i][r.choice((6,7))]=r.randrange(8,256)
        if f=='stale-root': s[2]='remake'
        if f=='live-dom': s[2]='rebuild'
        if f in('mix-mem','mix-dom') : s[2]='pass'
        f=(f,i)
    return kind,twin,S,after,f
def fresh(t,x,keep):   # every name bound inside gets the number of the choice
    N=set(re.findall(r'let (\w+) =',t))|set(re.findall(r'\|(\w+)\|',t))|{v for p in re.findall(r'let Keep \{([^}]*)\}',t) for v in re.findall(r': (\w+)',p)}|set(re.findall(r'Full\((\w+)\) =>',t))
    for l in re.findall(r'loop \((.*?)\) \{',t): N|=set(re.findall(r'(\w+) = ',l))
    N-=set(keep); return re.sub(r'\b('+'|'.join(sorted(N,key=len,reverse=True))+r')\b(?!\()',lambda m:m[1]+f'_{x}',t) if N else t
def choice(kind,s,x,o,f):
    j,two,a,b,con,where,va,vb=s; C=CON[con][0]; kA,kB='a','b' if two else 'a'
    eA='let hA = end(b); ' if two and f not in('mix-mem','mix-dom','forget') else ''; eB='let hB = end(a); ' if two else ''
    sA,xA=A.do(kind,a,kA,'A',va,f if f in('mix-mem','mix-dom','stale-root','live-dom') else None,'b'); sB,xB=A.do(kind,b,kB,'B',vb); sA=eA+sA; sB=eB+sB
    if f=='forget' and not two: sA,xA='','Slot::Empty'
    if f=='twice': sA=f'let hT = end({kA}); '+sA
    if PLAIN: t='{ '+sA+xA+' }'
    elif j=='if': t=f'if ({C}) {{ {sA}{xA} }} else {{ {sB}{xB} }}'
    elif j=='tag': t=f'match if ({C}) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {sA}{xA} }}, Right => {{ {sB}{xB} }}, }}'
    elif j=='alloc': t=f'match open(u8(2)) {{ Empty => {{ {sA}{xA} }}, Full(o) => {{ let u = end(o); {sB}{xB} }}, }}'
    elif j=='return': t=f'if ({C}) {{ {sA}return {xA}; }} else {{ unit }}; {sB}{xB}'
    elif j=='break': t=f'loop (i = usize(0)) {{ if (i >= n % usize(3)) {{ {sB}break {xB}; }} else {{ unit }}; if ({C}) {{ {sA}break {xA}; }} else {{ unit }}; continue(i + usize(1)); }}'
    else:
        sA,xA=A.do(kind,a,'p','A',va); nx=xA[len('Slot::Full('):-1]
        t=f'loop (p = a, q = b, i = usize(0)) {{ if (i >= n % usize(3)) {{ let h = end(q); break Slot::Full(p); }} else {{ unit }}; {sA}continue(q, {nx}, i + usize(1)); }}' if two else f'loop (p = a, i = usize(0)) {{ if (i >= n % usize(3)) {{ break Slot::Full(p); }} else {{ unit }}; {sA}continue({nx}, i + usize(1)); }}'
    t=fresh(t,x,('a','b','c','n')); fn=''
    if where=='fn': fn=f'fn g{x}(a: Keep{", b: Keep" if two else ""}, n: usize, c: bool) -> Slot {{\n    {t}\n}}\n'; return fn,f'g{x}({o}{", b0" if two else ""}, n, c)'
    return fn,re.sub(r'\bb\b(?!\()','b0',re.sub(r'\ba\b(?!\()',o,t))
def make(seed):
    kind,twin,S,after,f=plan(seed); F=''; two=S[0][1]; k=len(S)
    last=f'k{k-1}'
    use={'close':f'end({last})','read':f'let Keep {{ at: pk, mem: mk, life: lk }} = {last}; let y = loan_read(lk) {{ |s| let w = ref_from_ptr(read, pk, s); read(w@no) }}; let z = end(Keep {{ at: pk, mem: mk, life: lk }}); y' if kind=='ptr' else f'let y = loan_read({last}) {{ |w| read(w@no) }}; let z = end({last}); y',
     'index':'let t8 = Array<u8,8> { u8(0), u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7) }; '+(f'let Keep {{ at: pk, mem: mk, life: lk }} = {last}; let y = loan_read(lk) {{ |s| let w = ref_from_ptr(read, pk, s); read(w@no) }}; let z = end(Keep {{ at: pk, mem: mk, life: lk }}); ' if kind=='ptr' else f'let y = end({last}); ')+'loan_read(t8) { |q| read(element(array_span(q), usize(y))) }'}[after]
    body=use
    for x in range(k-1,-1,-1):
        o=f'k{x-1}' if x else 'a0'; g=f[0] if f and f[1]==x else None; fn,t=choice(kind,S[x],x,o,g); F=fn+F
        full=f'Full(k{x}) => {{ {body} }},'
        body=f'let r{x} = {t}; match r{x} {{ Empty => {{ u8(0) }}, {full} }}'
        if g=='before': body=f'let y{x}b = {{ {body} }}; let z{x}b = end({o}); y{x}b'
    main=f'match open(u8(5)) {{ Empty => {{ usize(0) }}, Full(a) => {{ '+('match open(u8(6)) { Empty => { let g = end(a); usize(0) }, Full(b) => { usize(f(a, b, n, c)) }, }' if two else 'usize(f(a, n, c))')+' }, }'
    return (W.PTR if kind=='ptr' else W.HEAP)+W.COMMON+F+f'fn f(a0: Keep{", b0: Keep" if two else ""}, n: usize, c: bool) -> u8 {{\n    {body}\n}}\nexport(c) fn go(c: bool, n: usize) -> usize {{ {main} }}\n'
def truth(seed):
    kind,twin,S,after,f=plan(seed)
    def run(c,n,fail):
        k=[0]
        def opn(v): k[0]+=1; return None if k[0]==fail else v
        v=opn(5)
        if v is None: return 0,1
        w=opn(6) if S[0][1] else None
        if S[0][1] and w is None: return 0,2
        op=lambda o,x,z:x if o in('pass','rebuild') else opn(z) if o=='make' else z
        for j,two,a,b,con,where,va,vb in S:
            if PLAIN: v=op(a,v,va)
            elif j=='carry':
                for i in range(n%3): v,w=(w,op(a,v,va)) if two else (op(a,v,va),None)
            else:
                left=opn(2) is None if j=='alloc' else CON[con][1](c,n) and (j!='break' or n%3>0); v=op(a,v,va) if left else op(b,w if two else v,vb)
            if v is None: return 0,k[0]
        return v,k[0]
    return run
def one(j):
    c,s,go=j; p=plan(s)
    if p[0]=='heap' and not p[1]: return s,p,None,'-'
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(s)); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            q=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',q.stderr+q.stdout); R.append('ok' if q.returncode==0 else m[1] if m and q.returncode in(3,4) else f'exit {q.returncode}')
        return s,p,R,M.native(d,truth(s),False) if go and not p[4] and R[1]=='ok' else '-'
def ask(c,L,k=0): return [t for t in ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),s,bool(k) and i%k==0) for i,s in enumerate(L)]) if t[2]]
if __name__=='__main__':
    C=collections.Counter; a=sys.argv[1:]; opt=lambda n:(a.pop(i+1),a.pop(i))[0] if n in a and (i:=a.index(n))>=0 else None
    K=int(opt('--run') or 0); save=opt('--save'); lst=opt('--list'); ids='--ids' in a; a=[x for x in a if x!='--ids']; s0,n=int(a[1]),int(a[2]); L=range(s0*2,s0*2+n); show=lambda l:len(l) if ids else [t[0] for t in l[:8]]
    if lst: open(lst,'w').write(''.join(f'{i}\t{p[0]}\t{p[4][0] if p[4] else "-"}\t{hashlib.sha256(make(s).encode()).hexdigest()}\n' for i,s in enumerate(L) if (p:=plan(s))[0]=='ptr' or p[1])); print('list',hashlib.sha256(open(lst,'rb').read()).hexdigest())
    N=ask(a[0],L,K); ok={t[0]:t[2]==['ok','ok'] for t in N}; G=[t for t in N if not t[1][4]]; B=[t for t in N if t[1][4]]
    for kd in('ptr','heap'): g=[t for t in G if t[1][0]==kd]; print(f'{kd}: right {len(g)} accepted {sum(ok[t[0]] for t in g)}','| by number of choices',{k:f'{sum(ok[t[0]] for t in g if len(t[1][2])==k)}/{sum(len(t[1][2])==k for t in g)}' for k in(1,2,3,4)},'| refused with',C(t[2][0] for t in g if not ok[t[0]]).most_common(6))
    h=[t for t in G if t[1][0]=='heap' and ok[t[0]]]; print('heap passes',len(h),'of these ptr passes',sum(ok[t[0]-1] for t in h)); w=[t for t in B if 'ok' in t[2]]; print('WRONG ACCEPTED',len(w),show(w),'of',len(B)); r=[t for t in B if t[2][0] in A.REAL[t[1][4][0]]]
    print('right ones refused with',sorted({t[2][0] for t in G if not ok[t[0]]})); print('wrong, refused for the real reason',len(r),dict(C(t[1][4][0] for t in r)),'for another',dict(C(t[1][4][0] for t in B if t not in r)),C(t[2][0] for t in B if t not in r).most_common(6)); d=[t for t in N if (t[2][0]=='ok')!=(t[2][1]=='ok')]; print('check and C differ',len(d),show(d)); x=[t for t in G if t[3][:5] not in('-','right')]; print('run',C(t[3][:5] for t in G),show(x),[] if ids else [t[3][:200] for t in x[:2]])
    if save: open(save,'w').write(''.join(f'{t[0]-s0*2}\t{t[2][0]}\t{t[2][1]}\n' for t in N))
    if len(a)>3: O={t[0]:t[2] for t in ask(a[3],L)}; l=[t for t in G if any(p=='ok'!=q for p,q in zip(O[t[0]],t[2]))]; print('LOST',len(l),show(l),C(t[2][0] for t in l).most_common(4),'gained',sum(ok[t[0]] and O[t[0]]!=['ok','ok'] for t in G))
