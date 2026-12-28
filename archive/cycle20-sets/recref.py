"""recref.py: recursive functions that hand on a `ref` to a struct with owned arrays (#2557, #2598, cycle 20).
  recref.py COMPILER SEED COUNT [--base COMPILER] [--jobs N] [--keep DIR] [--flat]
  recref.py --write SEED COUNT DIR
`read` programs hand on read-only refs to structs (spans and refs to plain numbers may write); `write` programs hand on a `ref<write, struct>`.
Each case is a good program and one bad program: the same text with one change. What is wrong in a bad one:
 test     a condition is not tested, or is tested for another array        result   the result of the inner call is used without a test
 stale    a test from before the inner call is used after it, though the call (or something further down) changes that place
 held     a span from before the call is used after the array was exchanged
 overlap  the body is right for separate arguments, but a call hands on the same place twice, and the write through one ends what was
          known through the other. (Pank allows such a call where the body does not mind.)      mode     a write through a read-only ref
Truth: runs by cycle19-scale/pank.py, of each function alone with separate arguments and of the caller, in random states. --flat writes the recursion as four functions without a cycle: a check of this set itself, and of today's compiler."""
import sys,random,subprocess,tempfile,pathlib,collections,json,re,time
from concurrent.futures import ProcessPoolExecutor
HERE=pathlib.Path(__file__).resolve().parent; sys.path.append(str(HERE.parent/'cycle19-scale')); import pank
C=pank.Cell; TOP=2**64-1
HEAD='''struct Net { data: HeapArray<u8>, next: HeapArray<usize>, root: usize, limit: usize }
struct Bag { data: HeapArray<u8>, used: usize, step: usize }
struct Pair { net: Net, bag: Bag, spare: Bag, count: usize }
'''
RENEW='''fn renew(h: ref<write,Bag>) -> unit {
    match try_heap_array<u8>(usize(1)) {
        None => { unit },
        Some(n) => { release_heap(replace(h@data, n)); },
    };
}
'''
ind=lambda t: '\n'.join('    '+l if l else l for l in t.split('\n'))
# A case: kind, parameters, result, value of a leaf, good body, {change: (what, body or None, caller or None)}, caller, helpers. REC( is the inner call.
def walk(r):
    P='n: ref<read,Net>, i: usize, d: usize'; again=r.choice(['read(element(z, i))','read(element(array_span(n@next), i))'])
    g=f'''let z = array_span(n@next);
if (i >= len(z) || d == usize(0)) {{ return usize(0); }} else {{ unit }};
let a = REC(n, read(element(z, i)), d - usize(1));
let b = {again};
if (a < usize(1000)) {{ a + b % usize(9) }} else {{ a }}'''
    return 'read',P,'usize','usize(0)',g,{'test1':('test',g.replace('i >= len(z) || ','')),'test2':('test',g.replace(' || d == usize(0)','')),'test3':('test',g.replace('i >= len(z)','i > len(z)')),
      'other':('test',g.replace('i >= len(z)','i >= len(array_span(n@data))')),'result':('result',g.replace('let b = '+again,'let b = '+again.replace(', i)',', a)')))}
def reach(r):
    P='n: ref<read,Net>, seen: span<write,u8>, i: usize'
    g='''let z = array_span(n@next);
if (i >= len(z) || i >= len(seen)) { return usize(0); } else { unit };
if (read(element(seen, i)) != u8(0)) { return usize(0); } else { unit };
store(element(seen, i), u8(1));
let a = REC(n, seen, read(element(z, i)));
store(element(seen, i), u8(2));
if (a < usize(100)) { a + usize(1) } else { a }'''
    top='fn top(p: ref<write,Pair>) -> usize { let n = p@net; let b = p@bag; ENTRY(n, array_span(b@data), usize(0)) }\n'
    return 'read',P,'usize','usize(0)',g,{'test1':('test',g.replace(' || i >= len(seen)','')),'test2':('test',g.replace('i >= len(z) || ','')),'result':('result',g.replace('store(element(seen, i), u8(2))','store(element(seen, a), u8(2))').replace('a + usize(1) }','a + usize(2) }'))},top
def reach_loop(r):
    P='n: ref<read,Net>, seen: span<write,u8>, i: usize'
    g='''if (i >= len(seen)) { return usize(0); } else { unit };
if (read(element(seen, i)) != u8(0)) { return usize(0); } else { unit };
store(element(seen, i), u8(1));
let z = array_span(n@next);
loop (k = i, c = usize(1)) {
    if (k < len(z)) {
        let more = REC(n, seen, read(element(z, k)));
        assert(c <= usize(100000) && more <= usize(100000));
        continue(k + usize(1), c + more);
    } else { break c; }
}'''
    return 'read',P,'usize','usize(0)',g,{'test1':('test',g.replace('k < len(z)','k <= len(z)')),'result':('result',g.replace('c = usize(1)','c = usize(2)').replace('continue(k + usize(1), c + more)','store(element(seen, more), u8(3));\n        continue(k + usize(1), c + more)')),'test2':('test',g.replace('if (i >= len(seen)) { return usize(0); } else { unit };\n',''))}
def evaluate(r):
    P='n: ref<read,Net>, i: usize, d: usize'
    g='''let z = array_span(n@next);
if (d == usize(0) || i >= len(z)) { return Option<usize>::None; } else { unit };
match REC(n, read(element(z, i)), d - usize(1)) {
    None => { Option<usize>::Some(read(element(z, i)) % usize(7)) },
    Some(v) => { if (v < len(z)) { Option<usize>::Some(read(element(z, v))) } else { Option<usize>::None } },
}'''
    return 'read',P,'Option<usize>','Option<usize>::None',g,{'result':('result',g.replace('v < len(z)',r.choice(['v <= len(z)','v < len(array_span(n@data))','i < len(z)']))),'test':('test',g.replace(' || i >= len(z)','')),'divide':('test',g.replace('% usize(7)','% read(n@limit)'))}
def compare(r):
    P='a: ref<read,Net>, b: ref<read,Net>, i: usize'
    g='''let x = array_span(a@data);
let y = array_span(b@data);
if (i >= len(x) || i >= len(y)) { return true; } else { unit };
let rest = REC(b, a, i + usize(1));
rest && read(element(x, i)) == read(element(y, i))'''
    top='fn top(p: ref<read,Net>) -> bool { ENTRY(p, p, usize(0)) }\n'
    return 'read',P,'bool','true',g,{'test1':('test',g.replace(' || i >= len(y)','')),'test2':('test',g.replace('i >= len(x) || ','')),'mode':('mode',g.replace('let rest','store(b@root, i);\nlet rest'))},top
def memo(r):
    P='n: ref<read,Net>, cost: ref<write,usize>, i: usize, d: usize'
    g='''let z = array_span(n@next);
if (i >= len(z) || d == usize(0)) { return usize(0); } else { unit };
let c = read(cost);
store(cost, if (c < usize(100)) { c + usize(1) } else { usize(0) });
let a = REC(n, cost, read(element(z, i)), d - usize(1));
let e = read(cost);
if (e < len(z)) { read(element(z, e)) } else { a }'''
    top='fn top(p: ref<write,Pair>) -> usize { let n = p@net; ENTRY(n, p@count, usize(0), usize(5)) }\n'
    return 'read',P,'usize','usize(0)',g,{'stale':('stale',g.replace('let a = REC','let small = read(cost) < len(z);\nlet a = REC').replace('e < len(z)','small')),'test':('test',g.replace('i >= len(z) || ',''))},top
def filler(r):
    """a read-only struct beside a written one"""
    P='n: ref<read,Net>, h: ref<write,Bag>, i: usize'
    g='''let z = array_span(n@data);
if (i >= len(z)) { return usize(0); } else { unit };
let u = read(h@used);
if (u < len(array_span(h@data)) && u < usize(1000)) { store(element(array_span(h@data), u), read(element(z, i))); store(h@used, u + usize(1)); } else { renew(h); store(h@used, usize(0)); };
let a = REC(n, h, i + usize(1));
let w = read(h@used);
if (w < len(array_span(h@data))) { store(element(array_span(h@data), w), read(element(z, i))); } else { unit };
a'''
    top='fn top(p: ref<write,Pair>) -> usize { let n = p@net; let b = p@bag; ENTRY(n, b, usize(0)) }\n'
    return 'write',P,'usize','usize(0)',g,{'stale':('stale',g.replace('let a = REC','let room = len(array_span(h@data));\nlet a = REC').replace('if (w < len(array_span(h@data)))','if (w < room)')),
       'held':('held',g.replace('let a = REC','let q = array_span(h@data);\nlet a = REC').replace('if (w < len(array_span(h@data))) { store(element(array_span(h@data), w)','if (w < len(q)) { store(element(q, w)')),
       'test':('test',g.replace('u < len(array_span(h@data)) && ',''))},top,RENEW
def parse(r):
    P='h: ref<write,Bag>, d: usize'
    use='if (read(h@used) < len(array_span(h@data))) { usize(read(element(array_span(h@data), read(h@used)))) } else { usize(0) }'
    g=f'''let at = read(h@used);
if (at >= len(array_span(h@data)) || d == usize(0)) {{ return usize(0); }} else {{ unit }};
store(h@used, at + usize(1));
let a = REC(h, d - usize(1));
let b = {use};
if (a < usize(100000)) {{ a + b }} else {{ a }}'''
    b1=g.replace('let a = REC','let ok = read(h@used) < len(array_span(h@data));\nlet a = REC').replace('if (read(h@used) < len(array_span(h@data))) {','if (ok) {')
    return 'write',P,'usize','usize(0)',g,{'stale':('stale',b1),'test':('test',g.replace(use,'usize(read(element(array_span(h@data), read(h@used))))')),'result':('result',g.replace(use,'usize(read(element(array_span(h@data), a)))')),
       'after':('stale',g.replace('let b =','store(h@used, read(h@used) + usize(1));\nlet b =').replace(use,'usize(read(element(array_span(h@data), at + usize(1))))'))}
def deeper(r):
    """the change stands further down, in a function that the cycle calls"""
    ch=r.choice(['renew(h);','store(h@step, usize(0));']); 
    H=RENEW+f'fn down(h: ref<write,Bag>) -> unit {{ lower(h); }}\nfn lower(h: ref<write,Bag>) -> unit {{ {ch} }}\n'
    P='h: ref<write,Bag>, i: usize, d: usize'
    if 'renew' in ch: cond='i < len(array_span(h@data))'; use='usize(read(element(array_span(h@data), i)))'
    else: cond='read(h@step) != usize(0)'; use='i / read(h@step)'
    g=f'''if (d == usize(0)) {{ down(h); return usize(0); }} else {{ unit }};
let a = REC(h, i, d - usize(1));
if ({cond}) {{ {use} }} else {{ a }}'''
    b=g.replace('let a = REC',f'if (!{{ {cond} }}) {{ return usize(0); }} else {{ unit }};\nlet a = REC').replace(f'if ({cond}) {{ {use} }} else {{ a }}',use)
    c=g.replace('let a = REC',f'let ok = {cond};\nlet a = REC').replace(f'if ({cond}) {{ {use}',f'if (ok) {{ {use}')
    return 'write',P,'usize','usize(0)',g,{'stale':('stale',b),'staleb':('stale',c)},None,H
def exchange(r):
    P='h: ref<write,Bag>, i: usize, d: usize'
    g='''if (d == usize(0)) { return usize(0); } else { unit };
renew(h);
let a = REC(h, i, d - usize(1));
let q = array_span(h@data);
if (i < len(q)) { store(element(q, i), u8(4)); } else { unit };
a'''
    return 'write',P,'usize','usize(0)',g,{'held':('held',g.replace('let q = array_span(h@data);\n','').replace('renew(h);','let q = array_span(h@data);\nrenew(h);')),'held2':('held',g.replace('let q = array_span(h@data);\n','').replace('renew(h);\nlet a','renew(h);\nlet q = array_span(h@data);\nlet a')),
       'test':('test',g.replace('i < len(q)','i <= len(q)'))},None,RENEW
def twins(r):
    P='a: ref<write,Bag>, b: ref<write,Bag>, d: usize'
    g='''if (d == usize(0)) { return usize(0); } else { unit };
let x = array_span(a@data);
let y = array_span(b@data);
if (d < len(x) && d < len(y)) { store(element(x, d), read(element(y, d))); } else { unit };
store(b@used, read(a@used) / usize(2));
REC(b, a, d - usize(1))'''
    top='fn top(p: ref<write,Pair>) -> usize { ENTRY(p@bag, p@spare, usize(4)) }\n'
    return 'write',P,'usize','usize(0)',g,{'test':('test',g.replace(' && d < len(y)',''))},top
def inside(r):
    """the whole struct beside a part of it"""
    P='p: ref<write,Pair>, d: usize'
    g='''let b = p@bag;
if (d == usize(0)) { store(b@used, read(p@count)); return usize(0); } else { unit };
store(b@used, d);
let a = REC(p, d - usize(1));
let c = p@bag;
let u = read(c@used);
if (u < len(array_span(c@data))) { usize(read(element(array_span(c@data), u))) } else { a }'''
    return 'write',P,'usize','usize(0)',g,{'stale':('stale',g.replace('let a = REC','if (read(b@used) >= len(array_span(b@data))) { return usize(0); } else { unit };\nlet a = REC').replace('if (u < len(array_span(c@data))) { usize(read(element(array_span(c@data), u))) } else { a }','usize(read(element(array_span(c@data), u)))'))}
def clash(r):
    """a write through one ref ends what was known through the other, but only where both reach the same place"""
    k=r.choice(['exchange','number','held']); w=r.choice(['write','read'])
    P=f'a: ref<{w},Bag>, b: ref<write,Bag>, i: usize, d: usize'
    B={'exchange':'if (i < len(array_span(a@data))) { renew(b); usize(read(element(array_span(a@data), i))) } else { usize(0) }',
       'number':'if (read(a@step) != usize(0)) { store(b@step, usize(0)); i / read(a@step) } else { usize(0) }',
       'held':'let z = array_span(a@data);\nrenew(b);\nif (i < len(z)) { usize(read(element(z, i))) } else { usize(0) }'}[k]
    turn=w=='write' and r.random()<.5; call='REC(b, a, i, d - usize(1))' if turn else 'REC(a, b, i, d - usize(1))'
    g=f'if (d == usize(0)) {{ return usize(0); }} else {{ unit }};\nlet c = {call};\nlet e = {{\n{ind(B)}\n}};\nif (c < usize(100)) {{ e }} else {{ c }}'
    top='fn top(p: ref<write,Pair>, i: usize) -> usize { ENTRY(p@bag, p@spare, i, usize(2)) }\n'
    bad={'overlap1':('overlap',g,top.replace('p@spare','p@bag')),'overlap2':('overlap',g.replace(call,'REC(b, b, i, d - usize(1))'))}
    return 'write',P,'usize','usize(0)',g,bad,top,RENEW
def part(r):
    """the whole struct beside a ref to a part of it"""
    P='p: ref<write,Pair>, b: ref<write,Bag>, i: usize, d: usize'
    g='''if (d == usize(0)) { return usize(0); } else { unit };
let c = REC(p, b, i, d - usize(1));
let own = p@bag;
if (i < len(array_span(b@data))) { renew(own); usize(read(element(array_span(b@data), i))) } else { c }'''
    q='''fn enter(p: ref<write,Pair>, i: usize) -> usize {
    match try_heap_array<u8>(usize(3)) {
        None => { usize(0) },
        Some(n) => {
            let k = Bag { data: n, used: usize(0), step: usize(1) };
            let v = loan_write(k) { |w| ENTRY(p, w, i, usize(2)) };
            let Bag { data, used, step } = k;
            release_heap(data);
            v
        },
    }
}
'''
    return 'write',P,'usize','usize(0)',g,{'overlap1':('overlap',g,'fn top(p: ref<write,Pair>, i: usize) -> usize { ENTRY(p, p@bag, i, usize(2)) }\n'),'overlap2':('overlap',g.replace('REC(p, b,','REC(p, p@bag,'))},q,RENEW
def mark(r):
    """a read-only struct beside a written number or span; it is wrong only where that place is inside the struct"""
    if r.random()<.5:
        P='n: ref<read,Net>, m: ref<write,usize>, i: usize, d: usize'
        g='''if (d == usize(0) || read(n@limit) == usize(0)) { return usize(0); } else { unit };
store(m, d - usize(1));
let a = i / read(n@limit);
let b = REC(n, m, i, d - usize(1));
if (a < b) { a } else { b }'''
        o,x='p@count','n@limit'
    else:
        P='n: ref<read,Net>, m: span<write,usize>, i: usize, d: usize'
        g='''let z = array_span(n@next);
if (d == usize(0) || i >= len(z)) { return usize(0); } else { unit };
if (read(element(z, i)) >= len(z)) { return usize(0); } else { unit };
if (i < len(m)) { store(element(m, i), usize(9)); } else { unit };
let a = read(element(z, read(element(z, i))));
let b = REC(n, m, a, d - usize(1));
if (a < b) { a } else { b }'''
        return 'read',P,'usize','usize(0)',g,{'overlap':('overlap',g,'fn top(p: ref<write,Pair>, i: usize) -> usize { let n = p@net; ENTRY(n, array_span(n@next), i, usize(3)) }\n')},'fn top(p: ref<write,Net>, q: ref<write,Net>, i: usize) -> usize { ENTRY(p, array_span(q@next), i, usize(3)) }\n'
    top='fn top(p: ref<write,Pair>, i: usize) -> usize { let n = p@net; ENTRY(n, %s, i, usize(3)) }\n'
    return 'read',P,'usize','usize(0)',g,{'overlap':('overlap',g,top%x)},top%o
def divisor(r):
    P='h: ref<write,Bag>, x: usize, d: usize'
    g='''if (d == usize(0)) { store(h@step, x / usize(2)); return usize(1); } else { unit };
let a = REC(h, x, d - usize(1));
let s = read(h@step);
if (s != usize(0)) { x / s } else { a }'''
    return 'write',P,'usize','usize(0)',g,{'stale':('stale',g.replace('let a = REC','if (read(h@step) == usize(0)) { return usize(0); } else { unit };\nlet a = REC').replace('if (s != usize(0)) { x / s } else { a }','x / s')),'test':('test',g.replace('if (s != usize(0)) { x / s } else { a }','x / s'))}
FAM=dict(walk=walk,reach=reach,reach_loop=reach_loop,evaluate=evaluate,compare=compare,memo=memo,filler=filler,parse=parse,deeper=deeper,exchange=exchange,twins=twins,inside=inside,clash=clash,part=part,mark=mark,divisor=divisor)
def build(P,R,leaf,body,top,helpers,shape,flat):
    A=', '.join(x.split(':')[0] for x in re.split(r', (?=\w+:)',P)); fn=lambda n,b: f'fn {n}({P}) -> {R} {{\n{ind(b)}\n}}\n'; t=HEAD+helpers
    if flat:
        t+=fn('f3',leaf)+''.join(fn(f'f{k}' if k else 'f',body.replace('REC(',f'f{k+1}(')) for k in(2,1,0))
    elif shape=='one': t+=fn('f',body.replace('REC(','f('))
    elif shape=='two': t+=fn('f',body.replace('REC(','g('))+fn('g',f'f({A})')
    else: t+=fn('f',body.replace('REC(','g('))+fn('g',body.replace('REC(','f('))
    return t+(top or '').replace('ENTRY(','f(')
def make(seed,flat=False):
    r=random.Random(seed); fam=r.choice(list(FAM)); x=(*FAM[fam](r),None,'')[:8]; kind,P,R,leaf,g,bad=x[:6]
    top=x[6] if len(x)>6 else None; H=(x[7] if len(x)>7 else '') or ''; shape=r.choice(['one','one','two','both']); k=r.choice(list(bad)); b=bad[k]
    return fam,kind,{'good':(None,build(P,R,leaf,g,top,H,shape,flat)),k:(b[0],build(b[3] if len(b)>3 else P,R,leaf,b[1],b[2] if len(b)>2 else top,H,shape,flat))}
# ---- the truth
class Short(pank.Program):
    def ev(s,e,env):
        if s.steps>4000: raise RecursionError
        return super().ev(e,env)
def truth(text,seed,tries=400):
    p=Short(text); r=random.Random(seed); us=lambda: ('usize',r.choice((0,0,1,1,2,3,4,6,TOP)))
    def heap(t,big=5): n=r.choice((0,1,2,3,big)); return pank.Heap(t,[C((t,r.choice((0,0,1,2)) if t=='u8' else r.choice((0,1,2,3,4,5)))) for _ in range(n)])
    rec=lambda t,**f: pank.Rec(t,{k:C(v) for k,v in f.items()})
    net=lambda: rec('Net',data=heap('u8'),next=heap('usize'),root=us(),limit=us()); bag=lambda: rec('Bag',data=heap('u8'),used=us(),step=us())
    def arg(t):
        m='write' if '<write' in t else 'read'
        if t.startswith('span'): u='usize' if 'usize' in t else 'u8'; h=heap(u); return pank.Span(m,u,h.c,0,len(h.c),h)
        if t.startswith('ref'): return pank.Ref(m,C(net() if 'Net' in t else bag() if 'Bag' in t else rec('Pair',net=net(),bag=bag(),spare=bag(),count=us()) if 'Pair' in t else us()))
        return us()
    ran=0
    for n in [x for x in p.p.fns if x in('f','g','top','enter')]:
        for _ in range(tries):
            p.steps=0; p.heaps=[]; a=[arg(t) for _,t in p.p.fns[n][0]]
            try: p.run(0,n,a); ran+=1
            except RecursionError: continue          # the stack ends: the language stops there
            except pank.Trap as e:
                if str(e).endswith(': assert'): continue
                return 'undefined',f'{n}: {e}'
    return ('fine' if ran else 'never ran'),None
def ck(c,p):
    b=time.time()
    try: q=subprocess.run([c,'--check',p],capture_output=True,text=True,timeout=120)
    except subprocess.TimeoutExpired: return 'TIMEOUT',120
    m=re.search(r'error\(\w+\)\[([A-Z0-9-]+)\]',q.stderr); return ('ok' if not q.returncode else m[1] if m and q.returncode==3 else f'crash {q.returncode}'),time.time()-b
def one(j):
    sys.setrecursionlimit(3000)
    seed,i,cs,keep,flat=j; fam,kind,F=make(seed*1000003+i,flat); o=[]
    with tempfile.TemporaryDirectory() as d:
        for k,(why,t) in F.items():
            p=pathlib.Path(keep or d)/f'{seed}-{i}-{k}.nl'; p.write_text(t); w=truth(t,i)
            o.append((f'{i}-{k}',kind,fam,why or 'good',*w,[ck(c,p) for c in cs]))
    return o
def main():
    A=sys.argv[1:]; opt=lambda n,d=None: (A.pop(A.index(n)+1),A.remove(n))[0] if n in A else d
    base=opt('--base'); jobs=int(opt('--jobs',4)); keep=opt('--keep'); flat='--flat' in A and not A.remove('--flat')
    if A[0]=='--write': cs=[]; seed,n,keep=int(A[1]),int(A[2]),A[3]
    else: cs=[A[0]]+([base] if base else []); seed,n=int(A[1]),int(A[2])
    if keep: pathlib.Path(keep).mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(jobs) as ex: R=[x for o in ex.map(one,[(seed,i,cs,keep,flat) for i in range(n)],chunksize=8) for x in o]
    wrong=[x[:6] for x in R if (x[3]=='good')!=(x[4]=='fine')]; print('label and runs disagree:',len(wrong),wrong[:6])
    if not cs: pathlib.Path(keep,'TRUTH.json').write_text(json.dumps({f'{seed}-{x[0]}.nl':x[1:6] for x in R},indent=0)); return
    print(f'{"kind":6}{"function":12}{"good":>6}{"passed":>8}{"bad":>6}{"passed (FALSE)":>16}  refused bad by code')
    for kind in('read','write'):
        for f in FAM:
            X=[x for x in R if x[1]==kind and x[2]==f]; g=[x for x in X if x[4]=='fine']; b=[x for x in X if x[4]=='undefined']
            if X: print(f'{kind:6}{f:12}{len(g):6}{sum(x[6][0][0]=="ok" for x in g):8}{len(b):6}{sum(x[6][0][0]=="ok" for x in b):16}  '+', '.join(f'{k} {v}' for k,v in collections.Counter(x[6][0][0] for x in b).most_common(3)))
    print('by change:',{w:f'{sum(x[6][0][0]!="ok" for x in R if x[3]==w)}/{sum(x[3]==w for x in R)} refused' for w in('test','result','stale','held','overlap','mode')})
    print('FALSE',[x[0] for x in R if x[4]=='undefined' and x[6][0][0]=='ok']); print('codes of refused good:',collections.Counter((x[2],x[6][0][0]) for x in R if x[4]=='fine' and x[6][0][0]!='ok').most_common(14))
    if base: print('LOST',[x[0] for x in R if x[6][1][0]=='ok'!=x[6][0][0]])
    print('slowest s',max((round(x[6][0][1],2),x[0]) for x in R),'crash',[x[0] for x in R if any('crash' in y[0] for y in x[6])])
if __name__=='__main__': main()
