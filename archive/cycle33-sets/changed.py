"""changed.py OUT: a second set for #2665, added on 2027-01-01 after Track F found a loss in f395ef15 that the first set could not see: every rewrite there carries the owner as it is. Here a function or a `match`
gets the owner, changes what it holds (or only reads it, takes it apart, makes it again in the same place, ends it), and gives it back: with no choice, before one, after one, both, twice, and inside a loop.
changed.py --measure COMPILER SET OUT.tsv, changed.py --report OUT.tsv [BASE.tsv]: the three entries of measure.py; what runs is compared with the model here."""
import sys,itertools,hashlib,pathlib,collections,tempfile,os
import rewrite as W, measure as M
from concurrent.futures import ThreadPoolExecutor
T={'ptr':'let Keep { at, mem, life } = z;','heap':'let Keep { data, no } = z;'}; B={'ptr':'Keep { at: at, mem: mem, life: life }','heap':'Keep { data: data, no: no }'}
PUT={'ptr':'loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@no, u8(V)) };','heap':'loan_write(data) { |w| let s = array_span(w); if (usize(0) < len(s)) { store(element(s, usize(0)), u8(V)) } else { unit } };'}
GET={'ptr':'let was = loan_read(life) { |s| let w = ref_from_ptr(read, at, s); read(w@no) };','heap':'let was = no;'}
def op(kind,o):
    """statements and the value for the arm that has `z: Keep`; the model: new number of a live owner, or None for ended"""
    t,b,p,g=T[kind],B[kind],PUT[kind],GET[kind]; c=b.replace('no: no','no: u8(V)'); H=kind=='heap'
    return {'write':(f'{t} {p} Slot::Full({c})',lambda v,n:30),
     'write-if':(f'{t} let u = if (n > usize(2)) {{ {p} u8(1) }} else {{ u8(0) }}; Slot::Full({b})' if not H else f'{t} let u = if (n > usize(2)) {{ u8(V) }} else {{ no }}; Slot::Full({b.replace("no: no","no: u")})',lambda v,n:30 if n>2 else v),
     'next':(f'{t} {g} let up = if (was < u8(200)) {{ was + u8(1) }} else {{ was }}; '+(f'{p.replace("u8(V)","up")} Slot::Full({b})' if not H else f'Slot::Full({b.replace("no: no","no: up")})'),lambda v,n:v+1),
     'read':(f'{t} {g} let u = twice(usize(was)); Slot::Full({b})',lambda v,n:v),
     'rebuild':(f'{t} Slot::Full({b})',lambda v,n:v),
     'again':(f'{t} let e = loan_exclusive_read(life) {{ |x1| destroy(at, x1) }}; let r2 = erase_slot<Page>(e); let p2 = into_slot<Page>(r2); let n2 = loan_read(life) {{ |s| initialize(p2, Page {{ no: u8(V) }}, s) }}; Slot::Full(Keep {{ at: n2, mem: mem, life: life }})' if not H else f'{t} let old = loan_write(data) {{ |w| let s = array_span(w); if (usize(1) < len(s)) {{ replace(element(s, usize(1)), u8(V)) }} else {{ u8(0) }} }}; Slot::Full({c})',lambda v,n:30),
     'domain':(f'{t} let e = loan_exclusive_read(life) {{ |x1| destroy(at, x1) }}; let r2 = erase_slot<Page>(e); finalize_domain(life); let l2 = lifetime_domain(); let p2 = into_slot<Page>(r2); let n2 = loan_read(l2) {{ |s| initialize(p2, Page {{ no: u8(V) }}, s) }}; Slot::Full(Keep {{ at: n2, mem: mem, life: l2 }})' if not H else None,lambda v,n:30),
     'end':('let gone = end(z); Slot::Empty',lambda v,n:None),
     'end-if':('if (n > usize(2)) { let gone = end(z); Slot::Empty } else { Slot::Full(z) }',lambda v,n:None if n>2 else v)}[o]
OPS=('write','write-if','next','read','rebuild','again','domain','end','end-if'); STY=('fn','keepfn','inline','result'); LAY=('alone','before','after','both','twice'); ADD=('','over','pass','match','body','turn')
FAULT=('ended','lost','leak','old','twice-closed')
def build(kind,lay,o,sty,add,fault=None):
    s,f=op(kind,o); fn=''; L=[]; E=['usize(r)']
    if s is None or (sty=='result' and lay not in('alone','before')) or (sty=='keepfn' and o[:3]=='end'): return None
    s=s.replace('u8(V)','u8(30)')
    if fault=='ended': s='let gone = end(z); Slot::Full(z)'
    if fault=='lost': s='Slot::Empty'
    arms=f'{{ Empty => {{ Slot::Empty }}, Full(z) => {{ {s} }}, }}'
    if sty=='fn': fn=f'fn step(k: Slot, n: usize) -> Slot {{ match k {arms} }}\n'
    if sty=='keepfn': fn=f'fn step1(z: Keep, n: usize) -> Keep {{ {s.replace("Slot::Full(","",1)[:-1] if "Slot::Full(" in s else s} }}\n'; arms='{ Empty => { Slot::Empty }, Full(z) => { Slot::Full(step1(z, n)) }, }'
    if sty=='keepfn' and fault: return None
    do=lambda new,old: f'let {new} = step({old}, n);' if sty=='fn' else f'let {new} = match {old} {arms};'
    ch='i == usize(0)' if add=='turn' else 'c'; cur='a0'
    L.append('let a0 = open(u8(5));' if sty!='result' else do('a0','open(u8(5))')); did=sty=='result'
    if lay in('before','both') and not did or lay in('alone','twice') and not did: L.append(do('a1',cur)); cur='a1'
    if lay=='twice': L.append(do('a2',cur)); cur='a2'
    if lay in('before','after','both'): L+=['let b = open(u8(6));',f'let k = if ({ch}) {{ let x = close(b); {cur} }} else {{ let y = close({cur}); b }};']; cur='k'
    if add=='over': L.append('let d4 = open(u8(8));')
    if add=='pass': L.append(f'let q0 = pass({cur});'); cur='q0'
    if add=='match': L.append(f'let q0 = match {cur} {{ Empty => {{ Slot::Empty }}, Full(z) => {{ Slot::Full(z) }}, }};'); cur='q0'
    prev=cur
    if lay in('after','both'): L.append(do('k9',cur)); cur='k9'
    L.append(f'let r = close({cur});' if fault!='leak' else 'let r = u8(1);')
    if fault=='old': L.append('let bad = close(a0);')
    if fault=='twice-closed': L.append(f'let bad = close({cur});')
    if add=='over': L.append('let m4 = close(d4);'); E.append('usize(m4)')
    res=' + '.join(E); loop=add in('body','turn')
    body='    loop (i = usize(0), sum = usize(0)) {\n        if (i >= usize(2)) { return sum; } else { unit };\n        '+'\n        '.join(L)+f'\n        continue(i + usize(1), {{ sum + {res} }} % usize(1000));\n    }}\n' if loop else '    '+'\n    '.join(L)+f'\n    {res}\n'
    t={'ptr':W.PTR,'heap':W.HEAP}[kind]+W.COMMON+fn+'export(c) fn go(c: bool, n: usize) -> usize {\n'+body+'}\n'
    def run(c,n,fail):
        m=W.M(c,n,fail); tot=0
        def g(x):
            v=m.o[x]
            if v is not None:
                m.o[x]=f(v,n)
                if m.o[x] is None: m.live-=1
        for i in range(2 if loop else 1):
            m.open('a',5)
            if lay!='after': g('a')
            if lay=='twice': g('a')
            x='a'
            if lay in('before','after','both'):
                m.open('b',6); t0=(i==0) if add=='turn' else c; m.close('b' if t0 else 'a'); x='a' if t0 else 'b'
            if add=='over': m.open('d',8)
            if lay in('after','both'): g(x)
            r=m.close(x)
            if add=='over': r+=m.close('d')
            tot=(tot+r)%1000 if loop else r
        assert m.live==0; return tot,m.count
    return t,run
def every():
    for kind,lay,o,sty,add in itertools.product(('ptr','heap'),LAY,OPS,STY,ADD):
        for f in (None,*(FAULT if add in('','match','body') and o in('write','again','rebuild') and sty!='keepfn' else ())):
            b=build(kind,lay,o,sty,add,f)
            if b and not(f=='old' and sty=='result' and lay=='alone'): yield 'bad' if f else 'good','.'.join(x for x in(kind,lay,o,sty,add or 'plain',f) if x),(kind,lay,o,sty,add,f),b
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='--measure':
        c,S,out=os.path.abspath(a[1]),pathlib.Path(a[2]),a[3]
        def one(j):
            d0,name,_,(t,run)=j; assert (S/d0/(name+'.nl')).read_text()==t
            with tempfile.TemporaryDirectory() as d:
                d=pathlib.Path(d); (d/'a.nl').write_text(t); k=M.call(c,['--check','a.nl'],d); e=M.call(c,['--emit-c-library','l','a.nl'],d); r='-'
                if e[0]==0: r='ACCEPTED' if d0=='bad' else M.native(d,run,False)
                m=M.program(c,t,d,d0!='bad')
            return d0,name,*k[:3],*e[:3],f'{k[3]:.2f}',f'{k[4]:.0f}',r,*m
        with ThreadPoolExecutor(4) as x,open(out,'w') as o:
            for r in x.map(one,every()): print(*r,sep='\t',file=o)
    elif a[0]=='--report':
        L=lambda f:{tuple(l.split('\t')[:2]):l.rstrip('\n').split('\t') for l in open(f)}; R=L(a[1]); C=collections.Counter; both=lambda r:r[2]==r[5]==r[11]=='0'; G=[k for k in R if k[0]=='good']; D=[k for k in R if k[0]=='bad']
        print('bad',len(D),'accepted by an entry',[k[1] for k in D if '0' in(R[k][2],R[k][5],R[k][11])][:5],C(R[k][3] for k in D).most_common(6))
        print('the three entries differ:',len(q:=[k[1] for k in R if len({R[k][2],R[k][5],R[k][11]})>1]),q[:6]); print('wrong when run:',[(k[1],R[k][10],R[k][13]) for k in G if R[k][10] not in('-','right') or R[k][13] not in('-','right')][:4],'right',sum(R[k][10]=='right' for k in G))
        for i,n in((1,'place'),(2,'what is done'),(3,'how'),(4,'with')):
            for kind in('ptr','heap'): print(f'  {kind} by {n}:',{x:f'{sum(both(R[k]) for k in G if k[1].split(".")[0]==kind and k[1].split(".")[i]==x)}/{sum(k[1].split(".")[0]==kind and k[1].split(".")[i]==x for k in G)}' for x in dict.fromkeys(k[1].split('.')[i] for k in G)})
        print('refused with:',C((k[1].split('.')[0],R[k][3],R[k][6],R[k][12]) for k in G if not both(R[k])).most_common(8))
        if len(a)>2:
            O=L(a[2])
            for i,n in((2,'--check'),(5,'library C'),(11,'C with main')): q=[k[1] for k in G if O[k][i]=='0'!=R[k][i]]; print(f'LOST at {n}:',len(q),q[:6],'| gained',sum(R[k][i]=='0'!=O[k][i] for k in G))
    else:
        O=pathlib.Path(a[0]); R=[]
        for d,name,_,(t,_) in every(): (O/d).mkdir(parents=True,exist_ok=True); (O/d/(name+'.nl')).write_text(t); R.append(f'{d}\t{name}\t{hashlib.sha256(t.encode()).hexdigest()}\n')
        (O/'LIST.tsv').write_text(''.join(R)); print(len(R),collections.Counter(r.split('\t')[0] for r in R),'sha256 of LIST.tsv',hashlib.sha256(''.join(R).encode()).hexdigest())
