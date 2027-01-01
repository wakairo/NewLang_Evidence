"""Every form of the axes of #2657 issuecomment-8271958403. python3 axes.py BASE CANDIDATE"""
import sys,collections,itertools
from concurrent.futures import ThreadPoolExecutor
import run
from chosen import OWN,COMMON
CL='Claim { root: %s, room: %s, rule: %s }'
def old(r,l): return f'loan_exclusive_read({l}) {{ |w| destroy({r}, w) }}'
def op(k,r,m,l,t):
    """statements, and the parts after them"""
    if k=='keep': return '',(r,m,l)
    if k[0]=='w': return f'loan_read({l}) {{ |s| let w{t} = ref_from_ptr(write, {r}, s); store(w{t}@seal, u8({k[1]})) }}; ',(r,m,l)
    if k=='remake': return f'let e{t} = {old(r,l)}; let n{t} = loan_read({l}) {{ |s| initialize(e{t}, Letter {{ seal: u8(2) }}, s) }}; ',(f'n{t}',m,l)
    if k=='reslot': return f'let e{t} = {old(r,l)}; let raw{t} = erase_slot<Letter>(e{t}); let p{t} = into_slot<Letter>(raw{t}); let n{t} = loan_read({l}) {{ |s| initialize(p{t}, Letter {{ seal: u8(2) }}, s) }}; ',(f'n{t}',m,l)
    if k=='redomain': return f'let e{t} = {old(r,l)}; let raw{t} = erase_slot<Letter>(e{t}); finalize_domain({l}); let f{t} = lifetime_domain(); let p{t} = into_slot<Letter>(raw{t}); let n{t} = loan_read(f{t}) {{ |s| initialize(p{t}, Letter {{ seal: u8(2) }}, s) }}; ',(f'n{t}',m,f'f{t}')
OPS=[('keep','keep'),('w1','keep'),('keep','w1'),('w1','w3'),('w1','w1')]+[p for k in('remake','reslot','redomain') for p in((k,'keep'),('keep',k),(k,k))]
def gen():
    for who,ops,src,carry,join,cond,where in itertools.product(('one-arm','one-both','two'),OPS,('struct','parts','sum','open','made'),('sum','struct'),('if','match','matchif'),('c','true'),('before','arm')):
        if who=='one-arm' and carry=='struct': continue          # no owner cannot be written
        if who=='one-arm' and ops[1]!='keep': continue           # the other arm ends it
        if src!='parts' and where=='arm' and False: continue
        parts={'a':('ar','am','al'),'b':('br','bm','bl')}
        def arm(n,x,k,end,t):
            s=''
            if end: s+=f'let q{t} = shut({"z"+end if where=="before" else CL%parts[end]}); '
            if not x: return s+'Cabinet::Vacant'
            r,m,l=parts[x]
            if where=='before':
                if k=='keep': return s+(f'Cabinet::Sealed(z{x})' if carry=='sum' else 'z'+x)
                s+=f'let Claim {{ root: {r}, room: {m}, rule: {l} }} = z{x}; '
            o,p=op(k,r,m,l,t); s+=o; v=CL%p
            return s+(f'Cabinet::Sealed({v})' if carry=='sum' else v)
        two=who=='two'
        X=arm(0,'a',ops[0],'b' if two else '','x')
        Y=arm(1,'b' if two else 'a' if who=='one-both' else '',ops[1],'a' if who!='one-both' else '','y')
        sel=f'if (p) {{ {X} }} else {{ {Y} }}'
        if join=='match': sel=f'match h {{ On => {{ {X} }}, Off => {{ {Y} }}, }}'
        if join=='matchif': sel=f'match h {{ On => {{ {sel} }}, Off => {{ {sel} }}, }}'
        flag='let h = if (p) { Flag::On } else { Flag::Off }; ' if join!='if' else ''
        if join=='match' and cond=='true': flag='let h = Flag::On; '
        body=flag+(sel if carry=='sum' else f'let k = {sel}; Cabinet::Sealed(k)')
        names='ab' if two else 'a'
        split=lambda n:f'let Claim {{ root: {n}r, room: {n}m, rule: {n}l }} = o{n}; '
        zs=''.join(f'let z{n} = {CL%parts[n]}; ' for n in names)
        if src=='parts':
            sig=', '.join(f'{n}r: ptr<Letter>, {n}m: Allocation, {n}l: LifetimeDomain' for n in names); body=(zs if where=='before' else '')+body
            pre=''.join(split(n) for n in names); arg=', '.join(', '.join(parts[n]) for n in names)
        elif src=='struct':
            sig=', '.join(f'o{n}: Claim' for n in names); arg=', '.join('o'+n for n in names); pre=''
            body=''.join(f'let z{n} = o{n}; ' if where=='before' else split(n) for n in names)+body
        elif src=='sum':
            sig=', '.join(f's{n}: Cabinet' for n in names); arg=', '.join(f'Cabinet::Sealed(o{n})' for n in names); pre=''
        else: sig='';arg='';pre=''
        if src in('sum','open','made'):
            inner=''.join(f'let z{n} = o{n}; ' if where=='before' else split(n) for n in names)+body
            if src=='made': inner=(zs if where=='before' else '')+body
            for n in reversed(names):
                fail='let q0 = shut(oa); Cabinet::Vacant' if n=='b' and src!='made' else f'let q0 = shut({CL%parts["a"]}); Cabinet::Vacant' if n=='b' else 'Cabinet::Vacant'
                if src=='made': inner=f'match try_allocate_one<Letter>() {{ None => {{ {fail} }}, Some(g{n}) => {{ let OneBacking {{ allocation: {n}m, raw: {n}w }} = g{n}; let {n}p = into_slot<Letter>({n}w); let {n}l = lifetime_domain(); let {n}r = loan_read({n}l) {{ |s| initialize({n}p, Letter {{ seal: u8(4) }}, s) }}; {inner} }}, }}'
                elif src=='sum' and n=='b': inner=f'match sb {{ Vacant => {{ {fail} }}, Sealed(ob) => {{ {inner} }}, }}'
                else: inner=f'match {"s"+n if src=="sum" else "open(u8(4))"} {{ Vacant => {{ {fail} }}, Sealed(o{n}) => {{ {inner} }}, }}'
                if src=='sum' and n=='a' and two: inner=inner.replace('Vacant => { Cabinet::Vacant }, Sealed(oa)','Vacant => { let q7 = close(sb); Cabinet::Vacant }, Sealed(oa)',1)
            body=inner
        f=f'sum Flag {{ On, Off, }}\nfn mk({sig+", " if sig else ""}p: bool) -> Cabinet {{ {body} }}\n'
        call=f'{pre}close(mk({arg+", " if arg else ""}{cond}))'
        if src in('struct','parts','sum'):
            for n in reversed(names): call=f'match open(u8(5)) {{ Vacant => {{ {"let q8 = shut(oa); " if n=="b" else ""}u8(0) }}, Sealed(o{n}) => {{ {call} }}, }}'
        yield '/'.join((who,'+'.join(ops),src,carry,join,cond,where)),OWN+COMMON+f+f'export(c) fn go(c: bool, d: bool) -> u8 {{ {call} }}\nfn main() -> unit {{ unit }}\n'
if __name__=='__main__':
    G=list(gen()); step=int(sys.argv[3]) if len(sys.argv)>3 else 1; G=G[::step]
    with ThreadPoolExecutor(4) as p: R=list(p.map(lambda g:[run.run(k,g[1]) for k in sys.argv[1:3]],G))
    c=collections.Counter(); w=collections.Counter()
    for (n,t),(a,b) in zip(G,R):
        A=(a[0]==0,a[1]==0); B=(b[0]==0,b[1]==0)
        lost=(A[0]and not B[0])or(A[1]and not B[1])
        q='LOST' if lost else 'gain' if B!=A else 'same'
        c[q,n.split('/')[0]]+=1
        if lost: w[n.split('/')[0],n.split('/')[1],n.split('/')[2],n.split('/')[5],b[2]]+=1
        if B[0]!=B[1]: print('SPLIT',n,a,b)
        if b[3] and b[3]!='動いた': print('BROKEN',n,b)
        if not B[0]: c['refused',n.split('/')[0],b[2]]+=1
        if b[0] not in(0,3): print('ODD',n,b[:3])
    print(len(G)); [print(k,v) for k,v in sorted(c.items())]; [print('LOST',k,v) for k,v in w.most_common(60)]
