"""received.py NEW [OLD] [--run]: a function that receives two Bare {at, mem} whose LifetimeDomain lies outside, and chooses inside (#2657, 06c94376).
  given  dom (the LifetimeDomain comes by value and goes back beside the chosen one) | ref (ref<read,LifetimeDomain>, both go back in order) | two (nothing of the Domain, both go back in order) | one (ref<read,LifetimeDomain>; one owner comes, every edge hands it back)
  A, B   rebuild | change | remake (the last with dom only; change not with two);  join  if | tag | break | return;  as  whole (Bare) | parts (ptr and Allocation apart) | made (apart, put together before the choice)
Wrong: mix-mem, same-twice, forget, twice, dom-in-arm inside the function; other-life (the caller's second one lies under another Domain, and the chosen one is ended under the first), ended (the caller ended it before), again (the caller uses it once more after), mix-call (the caller hands the two Allocations over in the wrong order; not with whole).
VIA=1: the caller reaches it through one more function; VIA=2: through a function that calls it in both arms of an `if`."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
import arms as Z; W,M=Z.W,Z.M
T='struct Page { no: u8 }\nstruct Bare { at: ptr<Page>, mem: Allocation }\nstruct Two { k: ptr<Page>, km: Allocation, o: ptr<Page>, om: Allocation }\nstruct Out { k: ptr<Page>, km: Allocation, life: LifetimeDomain }\nsum Side { Left, Right, }\n'
fin=lambda at,mem,life,k:f'let e{k} = loan_exclusive_read({life}) {{ |x{k}| destroy({at}, x{k}) }}; let w{k} = erase_slot<Page>(e{k}); deallocate({mem}, w{k}); '
def edge(g,o,s,t,v,f):
    """one edge: s is chosen, t is the other one"""
    u=''; at=f'p{s}'
    if f=='dom-in-arm': return f'finalize_domain(life); let l9 = lifetime_domain(); '+fin(f'p{t}',f'm{t}','l9',t),f'Out {{ k: {at}, km: m{s}, life: l9 }}'
    if g=='dom':
        if f!='forget': u+=fin(f'p{t}',f'm{s}' if f=='mix-mem' else f'm{t}','life',t)
        if f=='twice': u+=fin(f'p{t}',f'm{t}','life','q')
    if o=='change': u+=('let zz = loan_read(life) { |st| ' if g=='dom' else 'let zz = { let st = life; ')+f'let h = ref_from_ptr(write, {at}, st); store(h@no, u8({v})) }}; '
    if o=='remake': u+=f'let f{s} = loan_exclusive_read(life) {{ |x1| destroy({at}, x1) }}; let n{s} = loan_read(life) {{ |st| initialize(f{s}, Page {{ no: u8({v}) }}, st) }}; '; at=f'n{s}'
    if g=='dom': return u,f'Out {{ k: {at}, km: {f"m{t}" if f=="mix-mem" else f"m{s}"}, life: life }}'
    return u,f'Two {{ k: {at}, km: {f"m{t}" if f=="mix-mem" else f"m{s}"}, o: {f"p{s}" if f=="same-twice" else f"p{t}"}, om: {f"m{s}" if f in("mix-mem","same-twice") else f"m{t}"} }}'
def make(a,f=None):
    s=make0(a,f); v=os.environ.get('VIA')
    if not v: return s
    h=re.search(r'fn pick\((.*?)\) -> (\w+) ',s); P=h[1]; N=[x.split(':')[0].strip() for x in P.split(', ')]; M2={'1':N,'2':N}[v]
    i=s.index('export(c)'); w=f'fn via({P}) -> {h[2]} {{ pick({", ".join(M2)}) }}\n' if v=='1' else f'fn via({P}) -> {h[2]} {{ if (n == usize(1)) {{ pick({", ".join(N)}) }} else {{ pick({", ".join(N)}) }} }}\n'
    return s[:i]+w+s[i:].replace('pick(','via(')
def make0(a,f=None):
    if a[0]=='one': return single(a,f)
    g,A,B,j,w=a; R='Out' if g=='dom' else 'Two'
    def take(o,s,t,v,f=None):
        u,x=edge(g,o,s,t,v,f); op=''.join(f'let Bare {{ at: p{q}, mem: m{q} }} = {q}; ' for q in(s,t)) if w!='parts' else ''
        return op+u,x
    sA,xA=take(A,'a','b',4,f); sB,xB=take(B,'b','a',3)
    if j=='if': T1=f'if (c) {{ {sA}{xA} }} else {{ {sB}{xB} }}'
    elif j=='tag': T1=f'match if (c) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {sA}{xA} }}, Right => {{ {sB}{xB} }}, }}'
    elif j=='break': T1=f'loop (i = usize(0)) {{ if (i >= n % usize(3)) {{ {sB}break {xB}; }} else {{ unit }}; if (c) {{ {sA}break {xA}; }} else {{ unit }}; continue(i + usize(1)); }}'
    elif j=='return': T1=f'if (c) {{ {sA}return {xA}; }} else {{ unit }}; {sB}{xB}'
    if w=='made': T1='let a = Bare { at: qa, mem: ha }; let b = Bare { at: qb, mem: hb }; '+T1
    P='a: Bare, b: Bare' if w=='whole' else 'qa: ptr<Page>, ha: Allocation, qb: ptr<Page>, hb: Allocation' if w=='made' else 'pa: ptr<Page>, ma: Allocation, pb: ptr<Page>, mb: Allocation'; P+={'dom':', life: LifetimeDomain','ref':', life: ref<read,LifetimeDomain>','two':''}[g]
    X='Bare { at: pa, mem: ma }, Bare { at: pb, mem: mb }' if w=='whole' else 'pa, mb, pb, ma' if f=='mix-call' else 'pa, ma, pb, mb'; lb='lb' if f=='other-life' else 'la'
    call={'dom':f'pick({X}, la, c, n)','two':f'pick({X}, c, n)','ref':f'loan_read(la) {{ |st| pick({X}, st, c, n) }}'}[g]; pre=fin('pb','mb',lb,'y') if f=='ended' else ''
    un='let Out { k: kat, km, life: kl } = r; ' if g=='dom' else 'let Two { k: kat, km, o: oat, om } = r; '; l='kl' if g=='dom' else 'la'
    post=un+f'let y = loan_read({l}) {{ |s| let h = ref_from_ptr(read, {"pa" if f=="again" else "kat"}, s); read(h@no) }}; '+(fin('oat','om','la','o') if g!='dom' else '')+fin('kat','km',l,'k')+f'finalize_domain({l}); '+('finalize_domain(lb); ' if f=='other-life' else '')+'usize(y)'
    return T+f'''fn pick({P}, c: bool, n: usize) -> {R} {{
    {T1}
}}
export(c) fn go(c: bool, n: usize) -> usize {{
    match try_allocate_one<Page>() {{ None => {{ usize(0) }}, Some(ga) => {{
        let OneBacking {{ allocation: ma, raw: ra }} = ga; let la = lifetime_domain(); let sa = into_slot<Page>(ra); let pa = loan_read(la) {{ |s| initialize(sa, Page {{ no: u8(5) }}, s) }};
        match try_allocate_one<Page>() {{ None => {{ {fin('pa','ma','la','n')}finalize_domain(la); usize(0) }}, Some(gb) => {{
            let OneBacking {{ allocation: mb, raw: rb }} = gb; {'let lb = lifetime_domain(); ' if f=='other-life' else ''}let sb = into_slot<Page>(rb); let pb = loan_read({lb}) {{ |s| initialize(sb, Page {{ no: u8(6) }}, s) }};
            {pre}let r = {call}; {post}
        }}, }}
    }}, }}
}}
'''
def single(a,f):
    g,A,B,j,w=a
    def side(o,v,k,bad=None):
        if o=='pass' and w!='parts': return '','a'
        u='' if w=='parts' else 'let Bare { at: pa, mem: ma } = a; '
        if o=='change': u+=f'let z{k} = {{ let h = ref_from_ptr(write, pa, st); store(h@no, u8({v})) }}; '
        return u,'Bare { at: pa, mem: ma }'
    (sA,xA),(sB,xB)=side(A,4,1),side(B,3,2)
    if j=='if': t=f'if (c) {{ {sA}{xA} }} else {{ {sB}{xB} }}'
    elif j=='tag': t=f'match if (c) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {sA}{xA} }}, Right => {{ {sB}{xB} }}, }}'
    elif j=='break': t=f'loop (i = usize(0)) {{ if (i >= n % usize(3)) {{ {sB}break {xB}; }} else {{ unit }}; if (c) {{ {sA}break {xA}; }} else {{ unit }}; continue(i + usize(1)); }}'
    else: t=f'if (c) {{ {sA}return {xA}; }} else {{ unit }}; {sB}{xB}'
    if w=='made': t='let a = Bare { at: qa, mem: ha }; '+t
    P={'whole':'a: Bare','parts':'pa: ptr<Page>, ma: Allocation','made':'qa: ptr<Page>, ha: Allocation'}[w]; X='Bare { at: pa, mem: ma }' if w=='whole' else 'pa, mb' if f=='mix-call' else 'pa, ma'
    lb='lb' if f=='other-life' else 'la'; e='let Bare { at: kat, mem: km } = k; '; rd=f'let y = loan_read(la) {{ |s| let h = ref_from_ptr(read, {"pa" if f=="again" else "kat"}, s); read(h@no) }}; '
    return T+f'''fn pick({P}, st: ref<read,LifetimeDomain>, c: bool, n: usize) -> Bare {{
    {t}
}}
export(c) fn go(c: bool, n: usize) -> usize {{
    match try_allocate_one<Page>() {{ None => {{ usize(0) }}, Some(ga) => {{
        let OneBacking {{ allocation: ma, raw: ra }} = ga; let la = lifetime_domain(); let sa = into_slot<Page>(ra); let pa = loan_read(la) {{ |s| initialize(sa, Page {{ no: u8(5) }}, s) }};
        match try_allocate_one<Page>() {{ None => {{ {fin('pa','ma','la','n')}finalize_domain(la); usize(0) }}, Some(gb) => {{
            let OneBacking {{ allocation: mb, raw: rb }} = gb; {'let lb = lifetime_domain(); ' if f=='other-life' else ''}
            {fin('pa','ma','la','y') if f=='ended' else ''}let k = loan_read({lb}) {{ |st| pick({X}, st, c, n) }}; {e}{rd}{fin('kat','km','la','k')}{'finalize_domain(lb); ' if f=='other-life' else ''}finalize_domain(la); deallocate({'ma' if f=='mix-call' else 'mb'}, rb); usize(y)
        }}, }}
    }}, }}
}}
'''
def truth(a):
    g,A,B,j,w=a; val=lambda o,x,v:x if o in('pass','rebuild') else v
    def run(c,n,f): return (0,f) if f in(1,2) else (val(A,5,4) if c and (j!='break' or n%3) else val(B,5 if g=='one' else 6,3),2)
    return run
def every():
    for a in itertools.product(('one',),('pass','rebuild','change'),('pass','rebuild','change'),('if','tag','break','return'),('whole','parts','made')):
        if a[4]=='parts' and 'pass' in a[1:3]: continue
        yield a,None
        for f in ('ended',)+(('other-life',) if 'change' in a[1:3] else ())+(('mix-call',) if a[4]!='whole' else ()): yield a,f
    for a in itertools.product(('dom','ref','two'),('rebuild','change','remake'),('rebuild','change','remake'),('if','tag','break','return'),('whole','parts','made')):
        g,A,B,j,w=a
        if g!='dom' and 'remake' in(A,B) or g=='two' and 'change' in(A,B): continue
        yield a,None
        if (A,B) in(('rebuild','rebuild'),('change','change')):
            for f in(('mix-mem','forget','twice','dom-in-arm') if g=='dom' else ('mix-mem','same-twice'))+('other-life','ended','again')+(('mix-call',) if w!='whole' else ()): yield a,f
name=lambda a,f:'.'.join(a+((f,) if f else ()))
def one(q):
    c,a,f,go=q
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(a,f)); R=[]; msg=''
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}'); msg=msg or p.stderr[:200]
        return name(a,f),a,f,R,M.native(d,truth(a),False) if go and not f and R[1]=='ok' else '-',msg
def ask(c,run): return [*ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),*x,run) for x in every()])]
if __name__=='__main__':
    C=collections.Counter; run='--run' in sys.argv; A=[x for x in sys.argv[1:] if x!='--run']; N=ask(A[0],run); G=[t for t in N if not t[2]]; B=[t for t in N if t[2]]; ok={t[0]:t[3]==['ok','ok'] for t in N}
    print('right',len(G),'wrong',len(B),'sha256',hashlib.sha256(''.join(name(*x)+'\n'+make(*x) for x in every()).encode()).hexdigest()); print('| given | if | tag | break | return |\n'+'| --- '*5+'|')
    for g in('one','dom','ref','two'):
        for w in('whole','parts','made'): print(f'| {g}, {w} | '+' | '.join(f'{sum(ok[t[0]] for t in h)}/{len(h)}' for j in('if','tag','break','return') for h in[[t for t in G if t[1][0]==g and t[1][3]==j and t[1][4]==w]])+' |')
    print('WRONG ACCEPTED',[t[0] for t in B if 'ok' in t[3]]); print('wrong ones refused with',sorted(C((t[2],t[3][0]) for t in B).items())); print('right ones refused with',C((t[1][0],t[3][0]) for t in G if not ok[t[0]]).most_common(9),[(t[0],t[5]) for t in G if not ok[t[0]]][:3])
    print('check and C differ',[t[0] for t in N if (t[3][0]=='ok')!=(t[3][1]=='ok')]); print('run',C(t[4][:5] for t in G),[(t[0],t[4][:200]) for t in G if t[4][:5] not in('-','right')][:3])
    if len(A)>1: O={t[0]:t[3] for t in ask(A[1],False)}; print('LOST',[t[0] for t in G if any(x=='ok'!=y for x,y in zip(O[t[0]],t[3]))],'| gained',sum(ok[t[0]] and O[t[0]]!=['ok','ok'] for t in G),'| wrong accepted by the old one',sum('ok' in O[t[0]] for t in B))
