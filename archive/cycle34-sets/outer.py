"""outer.py NEW [OLD] [--run [K]] | --list: owners that are not alone: what §18.1e and §34.9 say of a Domain with other roots, a package of two roots, and a link inside.
  form  shared (two Bare {at, mem} under one Domain outside; one is chosen, the other ended) | extra (a Keep whose Domain also governs a root outside) | pair (one package with two roots under one Domain) | link (a Keep whose page points to a target outside)
  A, B  what each edge does to its package: pass | change | rebuild | remake | link (sets the link; form link only);  join  none | if | tag | alloc | return | break | carry;  `none` is no choice at all, only edge A: the control, which shows that the texts are right
Wrong: live-dom (the Domain ended with a root in it), dom-in-arm (an edge ends the Domain that governs the root outside), same-root, swap-roots (pair), mix-mem (shared), forget, dead-link (an edge ends the target), late-link (the target ended after the choice, the link followed).
`extra` and `pair` with anything but `if` and an unchanged package lie outside the least that the text promises: a refusal there is no failure; a wrong one accepted always is."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib,gzip
from concurrent.futures import ThreadPoolExecutor
import arms as Z; W,M=Z.W,Z.M
REAL={'live-dom':('P3-GOVERNED-ROOTS-LIVE',),'dom-in-arm':('P3-GOVERNED-ROOTS-LIVE',),'same-root':('P4-ALLOCATION-MISMATCH','ALLOCATED-ORIGIN-MISMATCH','P3-STALE-POINTER','P3-USE-AFTER-CONSUME'),'swap-roots':('P4-ALLOCATION-MISMATCH','ALLOCATED-ORIGIN-MISMATCH'),'mix-mem':('P4-ALLOCATION-MISMATCH','ALLOCATED-ORIGIN-MISMATCH'),
 'forget':('P5-SCOPE-OBLIGATION','P6-AVAILABILITY-JOIN','P14-BREAK-AVAILABILITY','P3-GOVERNED-ROOTS-LIVE'),'dead-link':('P3-STALE-POINTER',),'late-link':('P3-STALE-POINTER',)}
T='''struct Page { no: u8, next: Option<ptr<Page>> }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
struct Bare { at: ptr<Page>, mem: Allocation }
struct Pair { r1: ptr<Page>, o1: Allocation, r2: ptr<Page>, o2: Allocation, rule: LifetimeDomain }
sum Side { Left, Right, }
'''
NO='Option<ptr<Page>>::None'
fin=lambda at,mem,life,k:f'let e{k} = loan_exclusive_read({life}) {{ |x{k}| destroy({at}, x{k}) }}; let w{k} = erase_slot<Page>(e{k}); deallocate({mem}, w{k}); '
def op(o,at,mem,life,k,v):
    """text and the name of the root afterwards"""
    if o=='change': return f'loan_read({life}) {{ |s| let h = ref_from_ptr(write, {at}, s); store(h@no, u8({v})) }}; ',at
    if o=='link': return f'loan_read({life}) {{ |s| let h = ref_from_ptr(write, {at}, s); let old = replace(h@next, Option<ptr<Page>>::Some(pb)); store(h@no, u8({v})) }}; ',at
    if o=='remake': return f'let f{k} = loan_exclusive_read({life}) {{ |x1| destroy({at}, x1) }}; let n{k} = loan_read({life}) {{ |s| initialize(f{k}, Page {{ no: u8({v}), next: {NO} }}, s) }}; ',f'n{k}'
    return '',at
def choice(j,C,sA,xA,sB,xB,ty,carry,fns):
    if j=='none': return f'{{ {sA}{xA} }}'
    if j=='if': return f'if ({C}) {{ {sA}{xA} }} else {{ {sB}{xB} }}'
    if j=='tag': return f'match if ({C}) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {sA}{xA} }}, Right => {{ {sB}{xB} }}, }}'
    if j=='alloc': return f'match try_allocate_one<Page>() {{ None => {{ {sA}{xA} }}, Some(g) => {{ let OneBacking {{ allocation: gm, raw: gw }} = g; deallocate(gm, gw); {sB}{xB} }}, }}'
    if j=='break': return f'loop (i = usize(0)) {{ if (i >= n % usize(3)) {{ {sB}break {xB}; }} else {{ unit }}; if ({C}) {{ {sA}break {xA}; }} else {{ unit }}; continue(i + usize(1)); }}'
    return None
def take(o,src,k,v,f,life):   # a Keep or Pair taken apart and put together by one edge
    if o=='pass' and not f: return '',src
    t=f'let Keep {{ at: a{k}, mem: m{k}, life: l{k} }} = {src}; '; u,at=op(o,f'a{k}',f'm{k}',f'l{k}',k,v); return t+u,f'Keep {{ at: {at}, mem: m{k}, life: l{k} }}'
def make(a,f=None):
    form,A,B,j=a; C='c'; fn=''; gone='let y = loan_read(la) { |s| let h = ref_from_ptr(read, kat, s); read(h@no) }; '
    if form=='shared':
        u1,p1=op(A,'pa','ma','la','A',4); u2,p2=op(B,'pb','mb','la','B',3)
        sA=('' if f=='forget' else fin(*(('pb','ma') if f=='mix-mem' else ('pb','mb')),'la','b'))+u1; xA=f'Bare {{ at: {p1}, mem: {"mb" if f=="mix-mem" else "ma"} }}'; sB=fin('pa','ma','la','a')+u2; xB=f'Bare {{ at: {p2}, mem: mb }}'
        if j=='carry': u,p=op(A,'pc','mc','la','A',4); ch=f'loop (x = Bare {{ at: pa, mem: ma }}, z = Bare {{ at: pb, mem: mb }}, i = usize(0)) {{ if (i >= n % usize(3)) {{ let Bare {{ at: zt, mem: zm }} = z; {fin("zt","zm","la","b")}break x; }} else {{ unit }}; let Bare {{ at: pc, mem: mc }} = x; {u}continue(z, Bare {{ at: {p}, mem: mc }}, i + usize(1)); }}'
        else: ch=choice(j,C,sA,xA,sB,xB,'Bare',None,None)
        if f=='live-dom': post='let Bare { at: kat, mem: kmem } = k; finalize_domain(la); deallocate(kmem, kat); u8(0)'
        else: post='let Bare { at: kat, mem: kmem } = k; '+gone+fin('kat','kmem','la','z')+'finalize_domain(la); y'
    elif form in('extra','link'):
        src='o'; sA,xA=take(A,src,'A',4,f,'la'); sB,xB=take(B,src,'B',3,None,'la')
        if f=='dom-in-arm': sA='let Keep { at: aA, mem: mA, life: lA } = o; let fA = loan_exclusive_read(lA) { |x1| destroy(aA, x1) }; finalize_domain(lA); let lN = lifetime_domain(); let nA = loan_read(lN) { |s| initialize(fA, Page { no: u8(4), next: '+NO+' }, s) }; '; xA='Keep { at: nA, mem: mA, life: lN }'
        if f=='dead-link': xA=xA; sA=sA+('let Keep' and '') ; sA=sA.rstrip()+' '+fin('pb','mb','lA','q')
        pre='let o = Keep { at: pa, mem: ma, life: la }; '
        if j=='carry':
            s1,x1=(sA.replace('= o;','= p;'),xA) if f=='dom-in-arm' else take(A,'p','A',4,None,'la'); ch=f'loop (p = o, i = usize(0)) {{ if (i >= n % usize(3)) {{ break p; }} else {{ unit }}; {s1}continue({x1}, i + usize(1)); }}'
        else: ch=choice(j,C,sA,xA,sB,xB,'Keep',None,None)
        ch=pre+'let k = '+ch+'; '; d=fin('pb','mb','kl','b'); rd='let y = loan_read(kl) { |s| let h = ref_from_ptr(read, kat, s); '+('match read(h@next) { None => { read(h@no) }, Some(q) => { let t = ref_from_ptr(read, q, s); read(t@no) }, }' if form=='link' else 'read(h@no)')+' }; '
        e=fin('kat','kmem','kl','z')+'finalize_domain(kl); '
        post='let Keep { at: kat, mem: kmem, life: kl } = k; '+(rd+fin('kat','kmem','kl','z')+'finalize_domain(kl); '+d+'y' if f=='live-dom' else rd+e+'y' if f=='dead-link' else d+rd+e+'y' if f=='late-link' else rd+d+e+'y')
    else:
        def tk(o,k,v,f=None):
            if o=='pass' and not f: return '','o'
            u,at=op(o,f'a{k}',f'm{k}',f'l{k}',k,v); x=(f'b{k}',at) if f=='swap-roots' else (at,at) if f=='same-root' else (at,f'b{k}'); return f'let Pair {{ r1: a{k}, o1: m{k}, r2: b{k}, o2: q{k}, rule: l{k} }} = o; '+u,f'Pair {{ r1: {x[0]}, o1: m{k}, r2: {x[1]}, o2: q{k}, rule: l{k} }}'
        sA,xA=tk(A,'A',4,f); sB,xB=tk(B,'B',3); pre='let o = Pair { r1: pa, o1: ma, r2: pb, o2: mb, rule: la }; '
        if j=='carry': s1,x1=(t.replace('= o;','= p;') for t in tk(A,'A',4,f)); x1='p' if x1=='o' else x1; ch=f'loop (p = o, i = usize(0)) {{ if (i >= n % usize(3)) {{ break p; }} else {{ unit }}; {s1}continue({x1}, i + usize(1)); }}'
        else: ch=choice(j,C,sA,xA,sB,xB,'Pair',None,None)
        ch=pre+'let k = '+ch+'; '; post='let Pair { r1: kat, o1: kmem, r2: k2, o2: m2, rule: kl } = k; let y = loan_read(kl) { |s| let h = ref_from_ptr(read, kat, s); read(h@no) }; '+fin('k2','m2','kl','b')+fin('kat','kmem','kl','z')+'finalize_domain(kl); y'
    if form=='shared': ch='let k = '+ch+'; '
    return W.COMMON.split('fn close')[0]*0+T+fn+f'''export(c) fn go(c: bool, n: usize) -> usize {{
    match try_allocate_one<Page>() {{ None => {{ usize(0) }}, Some(ga) => {{
        let OneBacking {{ allocation: ma, raw: ra }} = ga; let la = lifetime_domain(); let sa = into_slot<Page>(ra); let pa = loan_read(la) {{ |s| initialize(sa, Page {{ no: u8(5), next: {NO} }}, s) }};
        match try_allocate_one<Page>() {{ None => {{ {fin('pa','ma','la','n')}finalize_domain(la); usize(0) }}, Some(gb) => {{
            let OneBacking {{ allocation: mb, raw: rb }} = gb; let sb = into_slot<Page>(rb); let pb = loan_read(la) {{ |s| initialize(sb, Page {{ no: u8(6), next: {NO} }}, s) }};
            let r = {{ {ch}{post} }};
            usize(r)
        }}, }}
    }}, }}
}}
'''
def truth(a):
    form,A,B,j=a; two=form=='shared'; val=lambda o,x,v:6 if o=='link' else x if o in('pass','rebuild') else v
    def run(c,n,f):
        if f==1: return 0,1
        if f==2: return 0,2
        k=2
        if j=='carry':
            v,w=5,6
            for _ in range(n%3): v,w=(w,val(A,v,4)) if two else (val(A,v,4),w)
            return v,k
        if j=='alloc': k=3
        left=True if j=='none' else f==3 if j=='alloc' else bool(c) and (j!='break' or n%3>0)
        return (val(A,5,4) if left else val(B,6 if two else 5,3)),k
    return run
def every():
    for form,A,B,j in itertools.product(('shared','extra','pair','link'),('pass','change','rebuild','remake','link'),('pass','change','rebuild','remake','link'),('none','if','tag','alloc','break','carry')):
        if (A=='link' or B=='link') and form!='link' or form=='link' and 'link' not in(A,B) or j in('none','carry') and B!='pass' or form=='shared' and 'rebuild' in(A,B) or form=='link' and (j in('none','carry') and A!='link'): continue
        a=(form,A,B,j); yield a,None
        if form=='shared' and A==B=='pass':
            for f in ('mix-mem','forget') if j!='carry' else (): yield a,f
        if form=='extra' and A==B=='pass': yield a,'live-dom'; yield a,'dom-in-arm'
        if form=='pair' and A=='rebuild' and B=='pass': yield a,'same-root'; yield a,'swap-roots'
        if form=='link' and A=='link' and B in('pass','change'):
            yield a,'late-link'
            if j!='carry': yield a,'dead-link'
name=lambda a,f:'.'.join(a+((f,) if f else ()))
def one(q):
    c,a,f,go=q
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(a,f)); R=[]; msg=''
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}'); msg=msg or p.stderr[:160]
        return name(a,f),a,f,R,M.native(d,truth(a),False) if go and not f and R[1]=='ok' else '-',msg
def ask(c,k=0): return [*ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),*x,bool(k) and i%k==0) for i,x in enumerate(every())])]
if __name__=='__main__':
    C=collections.Counter; A=sys.argv[1:]; L=list(every()); k=0
    if '--run' in A: i=A.index('--run'); k=int(A[i+1]) if i+1<len(A) and A[i+1].isdigit() else 1; A=A[:i]
    print('right',sum(not f for _,f in L),'wrong',sum(bool(f) for _,f in L),'sha256',hashlib.sha256(''.join(name(*x)+'\n'+make(*x) for x in L).encode()).hexdigest())
    if A[0]=='--list': sys.exit()
    N=ask(A[0],k); G=[t for t in N if not t[2]]; ok={t[0]:t[3]==['ok','ok'] for t in N}; J=('none','if','tag','alloc','break','carry'); print('\n| right ones | '+' | '.join(J)+' |\n'+'| --- '*7+'|')
    for fm in('shared','extra','pair','link'): print(f'| {fm} | '+' | '.join(f'{sum(ok[t[0]] for t in g)}/{len(g)}' if (g:=[t for t in G if t[1][0]==fm and t[1][3]==j]) else '-' for j in J)+' |')
    for t in N:
        if t[1][3]=='none' and (not t[2] and (not ok[t[0]] or t[4] not in('right','-')) or t[2] and t[3][0] not in REAL[t[2]]): print('CONTROL NOT AS MEANT',t[0],t[3],t[4][:120],t[5])
    B=[t for t in N if t[2]]; print('WRONG ACCEPTED',[t[0] for t in B if 'ok' in t[3]]); print('wrong ones refused for the real reason',sum(t[3][0] in REAL[t[2]] for t in B),'of',len(B),'| for another',dict(C((t[2],t[3][0]) for t in B if t[3][0] not in REAL[t[2]])))
    print('check and C differ',[t[0] for t in N if (t[3][0]=='ok')!=(t[3][1]=='ok')]); print('run',C(t[4][:5] for t in G),[(t[0],t[4][:160]) for t in G if t[4][:5] not in('-','right')][:4]); print('right ones refused with',C(t[3][0] for t in G if not ok[t[0]]).most_common(8))
    if len(A)>1: O={t[0]:t[3] for t in ask(A[1])}; l=[t for t in G if any(x=='ok'!=y for x,y in zip(O[t[0]],t[3]))]; print('LOST',len(l),[(t[0],t[3][0]) for t in l[:6]],'| gained',sum(ok[t[0]] and O[t[0]]!=['ok','ok'] for t in G))
