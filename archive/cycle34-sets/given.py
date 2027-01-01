"""given.py NEW SEED COUNT [OLD] [--run K]: a function that receives the parts of an owner (ptr, Allocation, LifetimeDomain), or the owner, and uses them in some arms and rounds only (#2676).
  given  parts | keep;  beside  nothing | a ref | a span | a second owner | a second owner in a sum;  1 to 4 steps, each write | read | remake (destroy, initialize), placed plain | in one arm | in both arms | in a loop (remake only plain or as the last step of both arms of the end)
  end  plain | in both arms | handed back | handed back from both arms, one of which makes the page anew.
Wrong by one fault: other-life (a step under the Domain of the second owner), mixed-mem, mixed-life, mixed-at (the caller mixes the parts of two owners), life-first (an arm ends the Domain before its root), leak-arm, twice-arm."""
import sys,os,re,random,pathlib,subprocess,tempfile,collections
from concurrent.futures import ThreadPoolExecutor
import arms as Z; W,M=Z.W,Z.M
CON=(('c',lambda c,n:bool(c)),('n < usize(3)',lambda c,n:n<3),('probe(n)',lambda c,n:n%2==0))
def plan(seed):
    r=random.Random(seed*15485863+7); given=r.choice(('parts','parts','keep')); beside=r.choice(('none','none','ref','span','keep','slot')); S=[]
    for _ in range(r.randint(1,4)): a=r.choice(('write','write','read','read','remake')); S.append((a,'plain' if a=='remake' else r.choice(('plain','one','both','loop')),r.randrange(1,40),r.randrange(1,40),r.randrange(3)))
    end=r.choice(('plain','arms','back','back-arms')); f=None
    if r.random()<.4:
        L=['life-first','leak-arm','twice-arm'] if end in('arms','back-arms') else []
        if beside=='keep' and given=='parts': L+=['mixed-mem','mixed-life','mixed-at','other-life']*2
        f=r.choice(L) if L else None
    return given,beside,S,end,r.randrange(3),f
def make(seed):
    given,beside,S,end,ec,f=plan(seed); k=[0]; at='at'; T='let y0 = u8(0); '; y='y0'; fault_at=random.Random(seed).randrange(len(S))
    def nm(x): k[0]+=1; return f'{x}{k[0]}'
    def step(a,v,at,life):
        s=nm('s'); w=nm('w')
        return f'loan_read({life}) {{ |{s}| let {w} = ref_from_ptr({"write" if a=="write" else "read"}, {at}, {s}); '+(f'store({w}@no, u8({v})); u8(0)' if a=='write' else f'read({w}@no) % u8(50)')+' }'
    for i,(a,p,v,u,cn) in enumerate(S):
        life='life2' if f=='other-life' and i==fault_at else 'life'; C=CON[cn][0]; z=nm('z'); ny=nm('y')
        if a=='remake':
            e,n=nm('e'),nm('n'); T+=f'let {e} = loan_exclusive_read({life}) {{ |x1| destroy({at}, x1) }}; let {n} = loan_read({life}) {{ |s| initialize({e}, Page {{ no: u8({v}) }}, s) }}; '; at=n; continue
        if p=='plain': T+=f'let {z} = {step(a,v,at,life)}; '
        elif p=='one': T+=f'let {z} = if ({C}) {{ {step(a,v,at,life)} }} else {{ u8(1) }}; '
        elif p=='both': T+=f'let {z} = if ({C}) {{ {step(a,v,at,life)} }} else {{ {step(a,u,at,life)} }}; '
        else: i1=nm('j'); T+=f'let {z} = loop ({i1} = usize(0), q{i1} = u8(0)) {{ if ({i1} >= n % usize(3)) {{ break q{i1}; }} else {{ unit }}; let h{i1} = {step(a,v,at,life)}; continue({i1} + usize(1), h{i1}); }}; '
        T+=f'let {ny} = {{ {y} / u8(2) }} + {{ {z} % u8(60) }}; '; y=ny
    def fin(at,x): return f'let e{x} = loan_exclusive_read(life) {{ |x{x}| destroy({at}, x{x}) }}; let r{x} = erase_slot<Page>(e{x}); finalize_domain(life); deallocate(mem, r{x}); '
    C=CON[ec][0]; L={'life-first':f'finalize_domain(life); let e9 = loan_exclusive_read(life) {{ |x9| destroy({at}, x9) }}; let r9 = erase_slot<Page>(e9); deallocate(mem, r9); ','leak-arm':'','twice-arm':fin(at,'7')+fin(at,'8')}
    beside_end={'keep':'let g2 = end(Keep { at: at2, mem: mem2, life: life2 }); ' if given=='parts' else 'let g2 = end(k2); ','slot':'let g2 = close(s2); '}.get(beside,''); use={'ref':'let t2 = read(b2); ','span':'let t2 = if (len(b2) == usize(0)) { u8(0) } else { read(element(b2, usize(0))) }; '}.get(beside,''); T=use+T
    hb=end.startswith('back'); ret='Keep' if hb else 'u8'; T+=f'let zz = loan_read(life) {{ |s| let w = ref_from_ptr(write, {at}, s); store(w@no, {y}) }}; ' if hb else ''
    if end=='plain': T+=beside_end+fin(at,'5')+y
    elif end=='arms': T+=beside_end+f'if ({C}) {{ {L[f] if f in L else fin(at,"5")}{y} }} else {{ {fin(at,"6")}{y} }}'
    elif end=='back': T+=beside_end+f'Keep {{ at: {at}, mem: mem, life: life }}'
    else:
        K=f'Keep {{ at: {at}, mem: mem, life: life }}'; re_=f'let e5 = loan_exclusive_read(life) {{ |x1| destroy({at}, x1) }}; let n5 = loan_read(life) {{ |s| initialize(e5, Page {{ no: u8(44) }}, s) }}; Keep {{ at: n5, mem: mem, life: life }}'
        if f=='life-first': re_=f'finalize_domain(life); let l9 = lifetime_domain(); Keep {{ at: {at}, mem: mem, life: l9 }}'
        if f=='leak-arm': re_=f'match open(u8(1)) {{ Empty => {{ {K} }}, Full(o9) => {{ o9 }}, }}'
        if f=='twice-arm': re_=fin(at,'7')+K
        T+=beside_end+f'if ({C}) {{ {re_} }} else {{ {K} }}'
    P='at: ptr<Page>, mem: Allocation, life: LifetimeDomain' if given=='parts' else 'k1: Keep'; T=T if given=='parts' else 'let Keep { at, mem, life } = k1; '+T
    P+={'none':'','ref':', b2: ref<read,u8>','span':', b2: span<read,u8>','keep':', at2: ptr<Page>, mem2: Allocation, life2: LifetimeDomain' if given=='parts' else ', k2: Keep','slot':', s2: Slot'}[beside]
    m=['at','mem','life','at2','mem2','life2']
    if f and f.startswith('mixed'): j={'at':0,'mem':1,'life':2}[f[6:]]; m[j],m[j+3]=m[j+3],m[j]
    U='let Keep { at, mem, life } = k; ' if given=='parts' else ''; A=', '.join(m[:3]) if given=='parts' else 'k'
    def call(x): r=f'f({A}{x}, n, c)'; return f'let kb = {r}; usize(end(kb))' if hb else f'usize({r})'
    go={'none':U+call(''),'ref':'let v2 = u8(3); '+U+f'let z2 = loan_read(v2) {{ |b| {call(", b")} }}; z2','span':'let v2 = Array<u8,2> { u8(3), u8(4) }; '+U+f'let z2 = loan_read(v2) {{ |b| {call(", array_span(b)")} }}; z2',
        'keep':f'match open(u8(6)) {{ Empty => {{ let g = end(k); usize(0) }}, Full(kk) => {{ {U}'+('let Keep { at: at2, mem: mem2, life: life2 } = kk; '+call(', '+', '.join(m[3:])) if given=='parts' else call(', kk'))+' }, }','slot':'let s2 = open(u8(6)); '+U+call(', s2')}[beside]
    return W.PTR+W.COMMON+f'fn f({P}, n: usize, c: bool) -> {ret} {{\n    {T}\n}}\nexport(c) fn go(c: bool, n: usize) -> usize {{ match open(u8(5)) {{ Empty => {{ usize(0) }}, Full(k) => {{ {go} }}, }} }}\n'
def truth(seed):
    given,beside,S,end,ec,f=plan(seed)
    def run(c,n,fail):
        if fail==1: return 0,1
        a=1
        if beside in('keep','slot'):
            a=2
            if fail==2 and beside=='keep': return 0,2
        v,y=5,0
        for s,p,x,u,cn in S:
            if s=='remake': v=x; continue
            C=CON[cn][1](c,n); z=0
            def do(x):
                nonlocal v
                if s=='write': v=x; return 0
                return v%50
            if p=='plain': z=do(x)
            elif p=='one': z=do(x) if C else 1
            elif p=='both': z=do(x if C else u)
            else:
                for _ in range(n%3): z=do(x)
            y=y//2+z%60
        if end=='back-arms' and CON[ec][1](c,n): y=44
        return y,a
    return run
REAL={'other-life':('P3-DOMAIN-MISMATCH','ALLOCATED-DOMAIN-MISMATCH'),'mixed-mem':('P4-ALLOCATION-MISMATCH','ALLOCATED-ORIGIN-MISMATCH'),'mixed-life':('P3-DOMAIN-MISMATCH','ALLOCATED-DOMAIN-MISMATCH'),'mixed-at':('P3-DOMAIN-MISMATCH','ALLOCATED-DOMAIN-MISMATCH','P4-ALLOCATION-MISMATCH'),'life-first':('P3-GOVERNED-ROOTS-LIVE','P3-USE-AFTER-CONSUME'),'leak-arm':('P5-SCOPE-OBLIGATION','P6-AVAILABILITY-JOIN'),'twice-arm':('P3-USE-AFTER-CONSUME','P3-STALE-POINTER')}
def one(q):
    c,s,go=q; f=plan(s)[5]
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(s)); R=[]; msg=''
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}'); msg=msg or p.stderr[:200]
        return s,f,R,M.native(d,truth(s),False) if go and not f and R[1]=='ok' else '-',msg
if __name__=='__main__':
    A=sys.argv[1:]; K=0
    if '--run' in A: i=A.index('--run'); K=int(A[i+1]); del A[i:i+2]
    C=collections.Counter; L=range(int(A[1]),int(A[1])+int(A[2])); ask=lambda c,k:[*ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),s,bool(k) and i%k==0) for i,s in enumerate(L)])]; N=ask(A[0],K); ok=lambda t:t[2]==['ok','ok']
    G=[t for t in N if not t[1]]; B=[t for t in N if t[1]]; print('right',len(G),'accepted',sum(map(ok,G)),'refused with',C(t[2][0] for t in G if t[2][0]!='ok').most_common(6),[(t[0],t[4]) for t in G if t[2][0]!='ok'][:2]); print('WRONG ACCEPTED',[(t[0],t[1]) for t in B if 'ok' in t[2]],'of',dict(C(t[1] for t in B)))
    print('wrong, refused for the real reason',sum(t[2][0] in REAL[t[1]] for t in B),'for another',C((t[1],t[2][0]) for t in B if t[2][0] not in REAL[t[1]]).most_common(8)); print('check and C differ',[(t[0],t[2]) for t in N if (t[2][0]=='ok')!=(t[2][1]=='ok')][:6]); print('run',C(t[3][:5] for t in G),[(t[0],t[3][:200]) for t in G if t[3][:5] not in('-','right')][:3])
    if len(A)>3: O=ask(A[3],0); l=[t for t,o in zip(N,O) if not t[1] and any(x=='ok'!=y for x,y in zip(o[2],t[2]))]; print('LOST',len(l),[(t[0],t[2][0]) for t in l[:6]],'gained',sum(not t[1] and ok(t) and not ok(o) for t,o in zip(N,O)))
