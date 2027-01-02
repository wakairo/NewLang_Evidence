#!/usr/bin/env python3
"""follow_end36.py EVERY NEWLANGC... [--run N] -- a function that follows links, ends roots and then the Domain.
Three roots r, q, s (s under the same Domain or another one), every way to link r and q, each place to follow r.next (and the next of it), each set of roots that the function ends, the Domain ended in an arm, after it, in a deeper function or by the caller, and a caller that ends the rest or uses something too late. The truth is a model: a follow needs a live target of the Domain d, each root ends once, and a Domain ends when nothing lives in it. Nothing is compared with another compiler."""
import collections,itertools,os,re,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
a=sys.argv[1:]; nrun=0
if '--run' in a: i=a.index('--run'); nrun=int(a[i+1]); del a[i:i+2]
EVERY=int(a[0]); CS=a[1:]
H="""struct N { k: u8, next: Option<ptr<N>> }
"""
O='Option<ptr<N>>'
def end(x,d='d'): return f"let e{x} = loan_exclusive_read({d}) {{ |w| destroy({x}, w) }}; deallocate(m{x}, erase_slot<N>(e{x})); "
def init(x,d,v): return f"let OneBacking {{ allocation: m{x}, raw: w{x} }} = g{x}; let t{x} = into_slot<N>(w{x}); let {x} = loan_read({d}) {{ |t| initialize(t{x}, N {{ k: u8({v}), next: {O}::None }}, t) }}; "
def link(x,y,d): return f"loan_read({d}) {{ |t| let w = ref_from_ptr(write, {x}, t); store(w@next, {O}::Some({y})) }}; "
NEXT="let n = loan_read(d) { |t| let w = ref_from_ptr(read, r, t); read(w@next) }; "
USE={'look':'','read':"let v = loan_read(d) { |t| let y = ref_from_ptr(read, z, t); read(y@k) }; ",'write':"loan_read(d) { |t| let y = ref_from_ptr(write, z, t); store(y@k, u8(7)) }; ",
 'deep':"let n2 = loan_read(d) { |t| let y = ref_from_ptr(read, z, t); read(y@next) }; match n2 { None => { unit }, Some(z2) => { let v = loan_read(d) { |t| let y = ref_from_ptr(read, z2, t); read(y@k) }; unit }, }; "}
SETS=['','r','q','rq','qr','rqs']
def make(rl,ql,sd,use,when,ends,fin,late,inline):
    """when: 'arm' finalizes inside the arm, 'after' follows first and ends after it, 'mid' follows when the first root has ended, 'return' leaves from the arm. fin: 'f' the function, 'deep' a function that it calls, 'caller'. late: what the caller does wrong, or ''."""
    dom={'r':'d','q':'d','s':sd}; nxt={'r':rl,'q':ql,'s':None}; live={'r':1,'q':1,'s':1}; dead=set(); ok=True
    # the function
    first=ends[:1] if when=='mid' else ''; rest=ends[len(first):]
    def follow(x):
        return x is None or (live[x] and dom[x]=='d')
    for x in first: live[x]=0
    if not live['r']: ok=False
    z=nxt['r']
    if ok and z:
        if use!='look' and not follow(z): ok=False
        if ok and use=='deep' and nxt[z] and not follow(nxt[z]): ok=False
    for x in rest:
        if dom[x]!='d': ok=False
        live[x]=0
    if fin!='caller':
        if any(live[x] and dom[x]=='d' for x in 'rqs'): ok=False
        dead.add('d')
    # the caller
    tail=''
    if late=='use': tail+="let u9 = loan_read(d) { |t| let w = ref_from_ptr(read, q, t); read(w@k) }; "; ok=ok and 'd' not in dead and live['q']
    todo=[x for x in 'rqs' if live[x]]
    if late=='skip' and todo: todo=todo[1:]; ok=False
    for x in todo:
        if dom[x] in dead: ok=False
        tail+=end(x,dom[x]); live[x]=0
    if fin=='caller': tail+='finalize_domain(d); '
    if sd=='c': tail+='finalize_domain(c); '
    E=''.join(end(x) for x in rest); F0=''.join(end(x) for x in first)
    D={'f':'finalize_domain(d)','deep':'fd(d)','caller':'unit'}[fin]
    some=USE[use]
    if when in('after','mid'): body=F0+NEXT+"match n { None => { unit }, Some(z) => { "+some+"unit }, }; "+E+D
    elif when=='arm': body=NEXT+"match n { None => { "+E+D+" }, Some(z) => { "+some+E+D+" }, }"
    else: body=NEXT+"match n { None => { unit }, Some(z) => { "+some+E+D+"; return u8(1); }, }; "+E+D+"; u8(2)"
    ps='r: ptr<N>, q: ptr<N>, s: ptr<N>, '+''.join(f'm{x}: Allocation, ' for x in sorted(ends))
    args='r, q, s, '+''.join(f'm{x}, ' for x in sorted(ends))
    fns='fn fd(d: LifetimeDomain) -> unit { finalize_domain(d) }\n' if fin=='deep' else ''
    ret='u8' if when=='return' else 'unit'
    if fin=='caller':
        ret='LifetimeDomain'
        if when=='return' : return None
        body=(body[:-len(D)]+'d') if when!='arm' else NEXT+"match n { None => { "+E+"d }, Some(z) => { "+some+E+"d }, }"
        call=f"let d = f({args}d0); "
    else: call=f"let o = f({args}d); "
    if inline:
        if when=='return' or fin=='caller': return None
        mid='let o = { '.replace('let o = { ','')+body.replace('fd(d)','finalize_domain(d)')+'; '; fns=''
    else: fns+=f"fn f({ps}d: LifetimeDomain) -> {ret} {{ {body} }}\n"; mid=call
    dn='d0' if fin=='caller' else 'd'
    main=f"let {dn} = lifetime_domain(); "+("let c = lifetime_domain(); " if sd=='c' else '')+init('r',dn,1)+init('q',dn,2)+init('s','c' if sd=='c' else dn,3)
    if rl: main+=link('r',rl,dn)
    if ql: main+=link('q',ql,dn)
    back=lambda x:f"let OneBacking {{ allocation, raw }} = {x}; deallocate(allocation, raw)"
    t=H+fns+"fn main() -> unit { match try_allocate_one<N>() { None => { unit }, Some(gr) => { match try_allocate_one<N>() { None => { "+back('gr')+" }, Some(gq) => { match try_allocate_one<N>() { None => { "+back('gr')+"; "+'let OneBacking { allocation: m2, raw: w2 } = gq; deallocate(m2, w2)'+" }, Some(gs) => { "+main+mid+tail+"unit }, } }, } }, } }\n"
    return t,ok
def all_():
    for rl,ql,sd,use,when,ends,fin,late,inl in itertools.product((None,'q','s','r'),(None,'r','s'),('d','c'),USE,('after','mid','arm','return'),SETS,('f','deep','caller'),('','use','skip'),(0,1)):
        if when=='mid' and not ends: continue
        if 's' in ends and sd=='c': continue
        m=make(rl,ql,sd,use,when,ends,fin,late,inl)
        if m: yield (rl or '-')+(ql or '-')+sd+'.'+use+'.'+when+'.'+(ends or '0')+'.'+fin+'.'+(late or 'ok')+'.'+('in' if inl else 'fn'),*m
if __name__=='__main__':
    A=list(all_()); P=A[::EVERY]; W=tempfile.mkdtemp(prefix='follow-')
    for n,t,ok in P: open(f'{W}/{n}.nl','w').write(t)
    def ck(x):
        q=subprocess.run([x[0],'--check',f'{W}/{x[1]}.nl'],capture_output=True,text=True)
        return 'ok' if not q.returncode else 'CRASH' if q.returncode<0 or 'INTERNAL' in q.stderr else (re.findall(r'\[([A-Z0-9-]+)\]',q.stderr) or ['?'])[0]
    print('programs',len(P),'of',len(A),'right',sum(p[2] for p in P),W)
    for c in CS:
        with ThreadPoolExecutor(4) as E: R=list(E.map(ck,[(c,p[0]) for p in P]))
        for kind in ('in','fn'):
            for good in (True,False):
                print(os.path.basename(c),kind,'right' if good else 'wrong',dict(collections.Counter(r for r,p in zip(R,P) if p[2]==good and p[0].endswith(kind)).most_common()))
        bad=[p[0] for r,p in zip(R,P) if r=='ok' and not p[2]]; print(os.path.basename(c),'WRONG ACCEPTED',len(bad),bad[:6])
        lost=[p[0] for r,p in zip(R,P) if r!='ok' and p[2] and p[0].endswith('fn')]; print('  right ones refused, split:',len(lost),lost[:4])
        if nrun:
            g=[p[0] for r,p in zip(R,P) if r=='ok' and p[2]]; g=g[::max(1,len(g)//nrun)]
            def run(n):
                x=f'{W}/{n}.x'; q=subprocess.run([c,'--emit-c17-to',x+'.c',f'{W}/{n}.nl'],capture_output=True)
                if q.returncode: return 'no C '+n
                q=subprocess.run(['gcc','-std=c17','-w','-O1','-fsanitize=address,undefined',x+'.c','-o',x],capture_output=True)
                if q.returncode: return 'gcc '+n
                return 'ran' if not subprocess.run([x],capture_output=True).returncode else 'FAILS '+n
            with ThreadPoolExecutor(4) as E: print('  run',collections.Counter(E.map(run,g)).most_common(4))
