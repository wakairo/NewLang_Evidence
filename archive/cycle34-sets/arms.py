"""arms.py NEW [OLD] [--run [K]] | --list: §18.1e as ruled in #2657 issuecomment-8281433395: every edge hands on one complete package, whatever its arm did to it.
  kind  ptr | heap (only what heap can say);  who  one: both edges start from a | two: edge A from a, edge B from b, each ends the other one
  A, B  pass | change (written) | rebuild (taken apart, put together) | remake (root destroyed, initialized again) | slot (the slot taken again) | dom (a new LifetimeDomain) | make (ended, a new one opened)
  join  if | tag | alloc (match on an allocation) | return | break | carry (`continue` hands on the package; for two, the parameters are swapped)   (heap is not compared for carry)
  after close | read | index (the content, below 8 on both edges, is an index) | old (a ptr taken before is read: right only if no edge has another root);  where  here | fn
Wrong ones, each with the reasons that count as the real one: range, mix-mem, mix-dom, stale-root, live-dom, forget, twice, before, old, same-twice (carry).
Lines: all right ones pass; no wrong one; and wrong ones are refused for the real reason, not because the form is not handled (counted apart)."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib,gzip
from concurrent.futures import ThreadPoolExecutor
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H.parent/'cycle33-sets')); import rewrite as W, measure as M
OPS=('pass','change','rebuild','remake','slot','dom','make'); SAME=('pass','change','rebuild')
REAL={'range':('SPAN-ELEMENT-BOUNDS',),'mix-mem':('P4-ALLOCATION-MISMATCH','ALLOCATED-ORIGIN-MISMATCH'),'mix-dom':('P3-DOMAIN-MISMATCH','ALLOCATED-DOMAIN-MISMATCH'),'stale-root':('P3-STALE-POINTER',),'live-dom':('P3-GOVERNED-ROOTS-LIVE','P8-RELATIVE-DOMAIN'),
 'forget':('P5-SCOPE-OBLIGATION','P6-AVAILABILITY-JOIN','P14-BREAK-AVAILABILITY','P14-ITERATION-ESCAPE'),'twice':('P3-USE-AFTER-CONSUME',),'before':('P3-USE-AFTER-CONSUME','P6-AVAILABILITY-JOIN'),'old':('P3-STALE-POINTER','ALLOCATED-DOMAIN-MISMATCH','P3-DOMAIN-MISMATCH'),'same-twice':('P3-USE-AFTER-CONSUME',)}
def do(kind,op,x,s,v,f=None,y=None):
    """statements and a Slot made from the Keep x; y: the other owner, for a fault"""
    if op=='pass' and not f: return '',f'Slot::Full({x})'
    if op=='make': return f'let g{s} = end({x}); ',f'open(u8({v}))'
    if kind=='heap':
        t=f'let Keep {{ data: d{s}, no: o{s} }} = {x}; '; return t,f'Slot::Full(Keep {{ data: d{s}, no: {f"u8({v})" if op=="change" else f"o{s}"} }})'
    t=f'let Keep {{ at: p{s}, mem: m{s}, life: l{s} }} = {x}; '; at,mem,life=f'p{s}',f'm{s}',f'l{s}'
    if f in('mix-mem','mix-dom'):
        t+=f'let Keep {{ at: p{s}2, mem: m{s}2, life: l{s}2 }} = {y}; '; o=(f'{at}, mem: {mem}2, life: {life}',f'{at}2, mem: {mem}, life: {life}2') if f=='mix-mem' else (f'{at}, mem: {mem}, life: {life}2',f'{at}2, mem: {mem}2, life: {life}')
        return t+f'let g{s} = end(Keep {{ at: {o[1]} }}); ',f'Slot::Full(Keep {{ at: {o[0]} }})'
    if op=='change': t+=f'loan_read({life}) {{ |s| let w = ref_from_ptr(write, {at}, s); store(w@no, u8({v})) }}; '
    if f=='live-dom': t+=f'finalize_domain({life}); let n{s}l = lifetime_domain(); '; life=f'n{s}l'
    elif op in('remake','slot','dom') :
        t+=f'let e{s} = loan_exclusive_read({life}) {{ |x1| destroy({at}, x1) }}; '; q=f'e{s}'
        if op!='remake':
            t+=f'let r{s} = erase_slot<Page>(e{s}); '
            if op=='dom': t+=f'finalize_domain({life}); let n{s}l = lifetime_domain(); '; life=f'n{s}l'
            t+=f'let i{s} = into_slot<Page>(r{s}); '; q=f'i{s}'
        t+=f'let n{s} = loan_read({life}) {{ |s| initialize({q}, Page {{ no: u8({v}) }}, s) }}; '; at=f'n{s}' if f!='stale-root' else at
    return t,f'Slot::Full(Keep {{ at: {at}, mem: {mem}, life: {life} }})'
def make(a,f=None):
    kind,who,A,B,join,after,where=a; two=who=='two'; va,vb=(200,3) if f=='range' else (4,3); kA,kB='a','b' if two else 'a'; y='b'
    eA='let hA = end(b); ' if two and f not in('mix-mem','mix-dom','forget') else ''; eB='let hB = end(a); ' if two else ''
    fa=f if f in('mix-mem','mix-dom','stale-root','live-dom') else None
    sA,xA=do(kind,A,kA,'A',va,fa,y); sB,xB=do(kind,B,kB,'B',vb); sA=eA+sA; sB=eB+sB
    if f=='forget' and not two: sA,xA='','Slot::Empty'
    if f=='twice' and not two: sA=f'let hA = end(a); '+sA
    C='c'
    if join=='none': j=sA+xA; j='{ '+j+' }'
    elif join in('if','tag'): j=f'if ({C}) {{ {sA}{xA} }} else {{ {sB}{xB} }}' if join=='if' else f'match if ({C}) {{ Side::Left }} else {{ Side::Right }} {{ Left => {{ {sA}{xA} }}, Right => {{ {sB}{xB} }}, }}'
    elif join=='alloc': j=f'match open(u8(2)) {{ Empty => {{ {sA}{xA} }}, Full(o) => {{ let u = end(o); {sB}{xB} }}, }}'
    elif join=='return': j=f'if ({C}) {{ {sA}return {xA}; }} else {{ unit }}; {sB}{xB}'
    elif join=='break': j=f'loop (i = usize(0)) {{ if (i >= n % usize(3)) {{ {sB}break {xB}; }} else {{ unit }}; if ({C}) {{ {sA}break {xA}; }} else {{ unit }}; continue(i + usize(1)); }}'
    else:   # carry: the package is a loop parameter, done to by A in each round
        sA,xA=do(kind,A,'p','A',va,fa,'q'); nx=xA[len('Slot::Full('):-1] if xA.startswith('Slot::Full(') else None
        if f=='forget': sA,nx='',None; return None
        if two: j=f'loop (p = a, q = b, i = usize(0)) {{ if (i >= n % usize(3)) {{ let h = end(q); break Slot::Full(p); }} else {{ unit }}; {sA}continue(q, {"q" if f=="same-twice" else nx}, i + usize(1)); }}'
        else: j=f'loop (p = a, i = usize(0)) {{ if (i >= n % usize(3)) {{ break Slot::Full(p); }} else {{ unit }}; {sA}continue({nx}, i + usize(1)); }}'
    P='a: Keep'+(', b: Keep' if two else ''); Q='a'+(', b' if two else '')
    if where=='fn': fn=f'fn g({P}, n: usize, c: bool) -> Slot {{\n    {j}\n}}\n'; j=f'g({Q}, n, c)'
    else: fn=''
    pre='let Keep { at: p0, mem: m0, life: l0 } = a; let a = Keep { at: p0, mem: m0, life: l0 }; ' if after=='old' else ''
    if after=='old': pre=pre.replace('= a; let a =','= a0; let a ='); P=P.replace('a: Keep','a0: Keep',1)
    use={'close':'end(k)','read':('let Keep { at: pk, mem: mk, life: lk } = k; let y = loan_read(lk) { |s| let w = ref_from_ptr(read, pk, s); read(w@no) }; let z = end(Keep { at: pk, mem: mk, life: lk }); y' if kind=='ptr' else 'let y = loan_read(k) { |w| read(w@no) }; let z = end(k); y'),
     'index':'let t8 = Array<u8,8> { u8(0), u8(1), u8(2), u8(3), u8(4), u8(5), u8(6), u8(7) }; '+('let Keep { at: pk, mem: mk, life: lk } = k; let y = loan_read(lk) { |s| let w = ref_from_ptr(read, pk, s); read(w@no) }; let z = end(Keep { at: pk, mem: mk, life: lk }); ' if kind=='ptr' else 'let y = end(k); ')+'loan_read(t8) { |q| read(element(array_span(q), usize(y))) }',
     'old':'let Keep { at: pk, mem: mk, life: lk } = k; let y = loan_read(lk) { |s| let w = ref_from_ptr(read, p0, s); read(w@no) }; let z = end(Keep { at: pk, mem: mk, life: lk }); y'}[after]
    end='match r { Empty => { u8(0) }, Full(k) => { '+('let z9 = end(k); ' if f=='twice' and two else '')+use+' }, }'
    if f=='before': end='let y9 = '+end+'; let z9 = end(a); y9'
    main=f'match open(u8(5)) {{ Empty => {{ usize(0) }}, Full(a) => {{ '+(f'match open(u8(6)) {{ Empty => {{ let g = end(a); usize(0) }}, Full(b) => {{ usize(f(a, b, n, c)) }}, }}' if two else 'usize(f(a, n, c))')+' }, }'
    return (W.PTR if kind=='ptr' else W.HEAP)+W.COMMON+fn+f'fn f({P}, n: usize, c: bool) -> u8 {{\n    {pre}let r = {j};\n    {end}\n}}\nexport(c) fn go(c: bool, n: usize) -> usize {{ {main} }}\n'
def truth(a):
    kind,who,A,B,join,after,where=a; two=who=='two'
    def run(c,n,f):
        k=[0]
        def opn(v): k[0]+=1; return None if k[0]==f else v
        v=opn(5)
        if v is None: return 0,1
        w=opn(6) if two else None
        if two and w is None: return 0,2
        op=lambda o,x,z:x if o in('pass','rebuild') else opn(z) if o=='make' else z
        if join=='carry':
            for i in range(n%3): v,w=(w,op(A,v,4)) if two else (op(A,v,4),None)
            return v or 0,k[0]
        if join=='none': return op(A,v,4) or 0,k[0]
        left=opn(2) is None if join=='alloc' else bool(c) and (join!='break' or n%3>0)
        r=op(A,v,4) if left else op(B,w if two else v,3)
        return r or 0,k[0]
    return run
def every():
    for a in itertools.product(('ptr','heap'),('one','two'),OPS,OPS,('if','tag','alloc','return','break','carry'),('close','read','index','old'),('here','fn')):
        kind,who,A,B,join,after,where=a
        if kind=='heap' and ({A,B}-{'pass','change','rebuild','make'} or after=='old' or join=='carry') or join=='return' and where=='here' or join=='carry' and (B!='pass' or A=='make' or after=='index'): continue
        if after=='index' and not(A in('change','remake','slot','dom','make') and B in('change','remake','slot','dom','make')) or 'make' in(A,B) and after=='index': continue
        ok=after!='old' or who=='one' and A in SAME and B in SAME
        yield a,None if ok else 'old'
        if not ok: continue
        if after=='index' and A==B=='change': yield a,'range'
        if after!='close' or where!='here' and join!='return' or kind=='heap' and A!='pass': continue
        if A==B=='pass' or join=='carry' and A=='pass':
            for f in ('before','twice','forget','mix-mem','mix-dom','same-twice'):
                if f in('mix-mem','mix-dom') and (who=='one' or kind=='heap' or join=='carry') or f=='same-twice' and not(join=='carry' and who=='two') or f!='same-twice' and join=='carry' and f!='before': continue
                yield a,f
        if A=='remake' and B=='pass' and kind=='ptr': yield a,'stale-root'
        if A=='rebuild' and B=='pass' and kind=='ptr': yield a,'live-dom'
name=lambda a,f:'.'.join(a+((f,) if f else ()))
def one(j):
    c,a,f,go=j
    with tempfile.TemporaryDirectory() as d:
        d=pathlib.Path(d); (d/'a.nl').write_text(make(a,f)); R=[]
        for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
            p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr+p.stdout); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}')
        return name(a,f),a,f,R,M.native(d,truth(a),False) if go and not f and R[1]=='ok' else '-'
def ask(c,k=0): return [*ThreadPoolExecutor(4).map(one,[(os.path.abspath(c),*x,bool(k) and i%k==0) for i,x in enumerate(every())])]
if __name__=='__main__':
    C=collections.Counter; A=sys.argv[1:]; L=list(every()); k=0
    if '--run' in A: i=A.index('--run'); k=int(A[i+1]) if i+1<len(A) and A[i+1].isdigit() else 1; A=A[:i]
    print('right',sum(not f for _,f in L),'wrong',sum(bool(f) for _,f in L),dict(C(f for _,f in L if f)),'sha256',hashlib.sha256(''.join(name(*x)+'\n'+make(*x) for x in L).encode()).hexdigest())
    if A[0]=='--list': sys.exit()
    if '--plain' in A:   # without any join: every op must pass and run right, every fault must be refused for its real reason; this shows that the texts say what they are meant to say
        A.remove('--plain'); P=[((k,w,o,'pass','none',u,'here'),None) for k in('ptr','heap') for w in('one','two') for o in OPS for u in('close','read','index','old') if not(k=='heap' and (o in('remake','slot','dom') or u=='old') or u=='index' and o in('pass','rebuild','make') or u=='old' and o not in SAME)]
        P+=[(('ptr','one' if f in('old','stale-root','live-dom','before','twice','forget','range') else 'two',o,'pass','none',u,'here'),f) for f,o,u in(('range','change','index'),('mix-mem','pass','close'),('mix-dom','pass','close'),('stale-root','remake','close'),('live-dom','rebuild','close'),('forget','pass','close'),('twice','pass','close'),('before','pass','close'),('old','remake','old'),('old','slot','old'),('old','dom','old'),('old','make','old'))]
        for t in ThreadPoolExecutor(4).map(one,[(os.path.abspath(A[0]),*x,True) for x in P]):
            good=t[3]==['ok','ok'] and t[4]=='right' if not t[2] else t[3][0] in REAL[t[2]]
            if not good: print('NOT AS MEANT',t[0],t[3],t[4][:150])
        print('plain',len(P)); sys.exit()
    N=ask(A[0],k); B=H/'results/5b1a13b0/arms.tsv.gz'
    O={t[0]:t[3] for t in ask(A[1])} if len(A)>1 else {(x:=l.rstrip('\n').split('\t'))[0]:x[1:3] for l in gzip.open(B,'rt')} if B.exists() else {}
    if os.environ.get('SAVE'): gzip.open(os.environ['SAVE'],'wt').write(''.join('\t'.join((t[0],*t[3],t[4][:40]))+'\n' for t in N))
    G=[t for t in N if not t[2]]; ok={t[0]:t[3]==['ok','ok'] for t in G}; J=('if','tag','alloc','return','break','carry')
    print('\n| right ones | '+' | '.join(J)+' |\n'+'| --- '*7+'|')
    q=lambda g:f'{sum(ok[t[0]] for t in g)}/{len(g)}' if g else '-'
    for kd in('ptr','heap'):
        for w in('one','two'): print(f'| {kd}, {w} | '+' | '.join(q([t for t in G if t[1][0]==kd and t[1][1]==w and t[1][4]==j]) for j in J)+' |')
    for o in OPS: print(f'| ptr, an edge does {o} | '+' | '.join(q([t for t in G if t[1][0]=='ptr' and t[1][4]==j and (t[1][2]==o or j!='carry' and t[1][3]==o)]) for j in J)+' |')
    for u in('close','read','index','old'): print(f'| ptr, after: {u} | '+' | '.join(q([t for t in G if t[1][0]=='ptr' and t[1][4]==j and t[1][5]==u]) for j in J)+' |')
    h=[t for t in G if t[1][0]=='ptr' and ok.get(t[0].replace('ptr','heap',1))]; print('heap passes:',len(h),'of these ptr passes:',sum(ok[t[0]] for t in h))
    bad=[t for t in N if t[2]]; print('\nWRONG ACCEPTED',[t[0] for t in bad if 'ok' in t[3]]); print('| wrong ones | programs | refused for the real reason | for another reason |\n| --- | --- | --- | --- |')
    for f in REAL:
        g=[t for t in bad if t[2]==f]; r=sum(t[3][0] in REAL[f] for t in g); print(f'| {f} | {len(g)} | {r} | {len(g)-r} {dict(C(t[3][0] for t in g if t[3][0] not in REAL[f]).most_common(4))} |')
    print('check and C differ',len(q2:=[t[0] for t in N if (t[3][0]=='ok')!=(t[3][1]=='ok')]),q2[:4]); print('run',C(t[4][:5] for t in G),[(t[0],t[4][:160]) for t in G if t[4][:5] not in('-','right')][:4])
    for kd in('ptr','heap'): print(kd,'right, refused with',C(t[3][0] for t in G if t[1][0]==kd and t[3][0]!='ok').most_common(9))
    if O: l=[t for t in G if any(x=='ok'!=y for x,y in zip(O[t[0]],t[3]))]; print('LOST',len(l),[(t[0],t[3][0]) for t in l[:6]],'| gained',sum(ok[t[0]] and O[t[0]]!=['ok','ok'] for t in G))
