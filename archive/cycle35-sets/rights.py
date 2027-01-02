"""rights.py NEW [OLD] [--ids]: the right to write through a ptr that an owner holds, when a loop carries the owner (#2684, the axis that the sets of cycles 33 and 34 lacked).
  first, other  the right of the ptr of the owner that enters, and of the one that takes its place:  init (from initialize) | write, read (ptr_from_ref of such a ref)
  how    keep (never replaced) | slot (destroyed and initialized again in the same storage) | swap (two owners are carried and exchanged) | once (the second one waits outside in a sum and is taken at most once)
  carry  struct | sum;  form  cont (each arm continues) | let (the arms give the owner, one continue);  side  which arm replaces;  nest  one loop | two (the inner loop carries it, the outer one too) | fn (the loop is a function that is given the owners)
  use    where: arm (the arm that does not replace) | head (before the choice) | end (after the loop);  by: write | poke (a function that takes the owner, writes and gives it back) | read
--known: the choice is `i == 0` instead of a parameter and the first round always replaces, so the other arm only ever sees the second owner; where the first one is `read` and the second one not, the program is right, and C ruled that it may be refused (#2684, issuecomment-8295096068).
Otherwise every condition is a parameter, so every path counts: the program is wrong if, on some path, the use writes and the ptr there has the right `read`. Truth is computed here by following the rights, not by a compiler."""
import sys,os,re,itertools,pathlib,subprocess,tempfile,collections,hashlib
from concurrent.futures import ThreadPoolExecutor
AX=dict(first=('init','write','read'),other=('init','write','read'),how=('keep','slot','swap','once'),carry=('struct','sum'),form=('cont','let'),side=(0,1),nest=('one','two','fn'),where=('arm','head','end'),by=('write','poke','read'))
KNOWN='--known' in sys.argv
TOP='''struct Page { no: u8 }
struct Keep { at: ptr<Page>, mem: Allocation, life: LifetimeDomain }
sum Slot { Empty, Full(Keep), }
fn end(k: Keep) -> u8 { let Keep { at, mem, life } = k; let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@no) }; let e = loan_exclusive_read(life) { |x| destroy(at, x) }; deallocate(mem, erase_slot<Page>(e)); finalize_domain(life); v }
fn close(k: Slot) -> u8 { match k { Empty => { u8(0) }, Full(z) => { end(z) }, } }
fn poke(k: Keep) -> Keep { let Keep { at, mem, life } = k; loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@no, u8(9)) }; Keep { at: at, mem: mem, life: life } }
'''
def right(a,p,life): return {'init':'','write':f'let {a} = loan_read({life}) {{ |s| let x = ref_from_ptr(write, {p}, s); ptr_from_ref(x) }}; ','read':f'let {a} = loan_read({life}) {{ |s| let x = ref_from_ptr(read, {p}, s); ptr_from_ref(x) }}; '}[a_r(a)]
a_r=lambda a:a.split('_')[0]
def fresh(r,t,life,slot):   # initialize into slot; the ptr is then named {r}_{t}
    return f'let b{t} = loan_read({life}) {{ |s| initialize({slot}, Page {{ no: u8(3) }}, s) }}; '+(f'let init_{t} = b{t}; ' if r=='init' else right(f'{r}_{t}',f'b{t}',life))
def alloc(r,t,fail): return f'    let g{t} = match try_allocate_one<Page>() {{ None => {{ {fail}return u8(255); }}, Some(x) => {{ x }}, }};\n    let OneBacking {{ allocation: m{t}, raw: w{t} }} = g{t}; let l{t} = lifetime_domain(); let s{t} = into_slot<Page>(w{t}); {fresh(r,t,f"l{t}",f"s{t}")}let k{t} = Keep {{ at: {r}_{t}, mem: m{t}, life: l{t} }};\n'
def make(a):
    first,other,how,carry,form,side,nest,where,by=a; S=carry=='sum'; T='Slot' if S else 'Keep'; two=how in('swap','once')
    def use(x):    # statements; the owner comes back as the name u
        b={'write':'let Keep { at, mem, life } = %s; loan_read(life) { |s| let w = ref_from_ptr(write, at, s); store(w@no, u8(8)) }; %s','read':'let Keep { at, mem, life } = %s; let v = loan_read(life) { |s| let r = ref_from_ptr(read, at, s); read(r@no) }; %s','poke':'let y = poke(%s); %s'}[by]
        back='y' if by=='poke' else 'Keep { at: at, mem: mem, life: life }'
        return f'match {x} {{ Empty => {{ Slot::Empty }}, Full(z) => {{ {b%("z",f"Slot::Full({back})")} }}, }}' if S else '{ '+b%(x,back)+' }'
    def again(x):
        b=f'let Keep {{ at: a1, mem: m1, life: d1 }} = %s; let e1 = loan_exclusive_read(d1) {{ |x1| destroy(a1, x1) }}; {fresh(other,"n","d1","e1")}'; back=f'Keep {{ at: {other}_n, mem: m1, life: d1 }}'
        return f'match {x} {{ Empty => {{ Slot::Empty }}, Full(z) => {{ {b%"z"}Slot::Full({back}) }}, }}' if S else '{ '+b%x+back+' }'
    more={'swap':', o = '+('Slot::Full(k2)' if S else 'k2'),'once':', o = Slot::Full(k2)'}.get(how,''); start='Slot::Full(k1)' if S else 'k1'
    h='let h = '+use('l')+'; ' if where=='head' else ''; l='h' if h else 'l'
    idle=use('l') if where=='arm' else l
    wrap=lambda z:f'Slot::Full({z})' if S else z
    # the arm that replaces gives (owner, other)
    if how=='keep': R=('',l,'')
    elif how=='slot': R=(f'let m = {again(l)}; ','m','')
    elif how=='swap': R=('','o',', '+l)
    else: R=('OPEN','','')
    I=(f'let m = {idle}; ','m',', o' if two else '')
    def arm(x,go):
        if x[0]!='OPEN': return x[0]+go(x[1],x[2])
        return f'match o {{ Empty => {{ {go(l,", Slot::Empty")} }}, Full(f) => {{ let old = {"close" if S else "end"}({l}); {go(wrap("f"),", Slot::Empty")} }}, }}'
    bodyof=lambda go:f'if (c) {{ {arm(R if side==0 else I,go)} }} else {{ {arm(I if side==0 else R,go)} }}'
    if form=='cont': step=lambda i:bodyof(lambda x,o:f'continue({x}{o}, {i} + usize(1));')
    else: step=lambda i:f'let m = {bodyof(lambda x,o:x)}; continue(m, {i} + usize(1));'
    OT='Slot' if how=='once' or S else 'Keep'; out=f'let z2 = {"close" if OT=="Slot" else "end"}(o); break l;' if two else 'break l;'
    loop=lambda l,o,i:f'loop (l = {l}{o}, {i} = usize(0)) {{ if ({i} >= n) {{ {out} }} else {{ unit }}; {h}{step(i)} }}'
    L=loop(start,more,'i')
    if nest=='two':
        L=f'loop (l = {start}, i = usize(0)) {{ if (i >= n) {{ break l; }} else {{ unit }}; let m = {loop("l","","j")}; continue(m, i + usize(1)); }}'
    fn=''
    if nest=='fn':
        fn=f'fn run(c: bool, n: usize, l0: {T}{f", o0: {OT}" if two else ""}) -> {T} {{ {loop("l0",", o = o0" if two else "","i")} }}\n'; L=f'run(c, n, {start}{", "+more.split("= ",1)[1] if two else ""})'
    fin=f'let t = {L}; '+"let q = t; "+('let r = '+use('q')+'; ' if where=='end' else '')+f'{"close" if S else "end"}({"r" if where=="end" else "q"})'
    return TOP+fn+'export(c) fn go(c: bool, n: usize) -> u8 {\n'+alloc(first,'1','')+(alloc(other,'2','let z9 = end(k1); ') if two else '')+f'    {fin}\n}}\n'
def good(a):
    first,other,how,carry,form,side,nest,where,by=a
    if by=='read': return True
    head={first}|(set() if how=='keep' else {other})   # what may stand at the head of a round, and after the loop
    return 'read' not in head   # the use at the head, in the idle arm and at the end all see the whole set: c and n are parameters
def every():
    for a in itertools.product(*AX.values()):
        if a[2]=='keep' and (a[1]!='init' or a[5]): continue
        if a[2] in('swap','once') and (a[4]=='let' or a[6]=='two'): continue   # a struct of two owners is not in the language, so the two cannot be given together
        yield a
def known():
    for a in every():
        if a[2]!='keep' and a[5]==0 and a[6]!='two' and a[7]=='arm' and a[8]!='read': yield a
def one(j):
    a,C=j; R=[]
    with tempfile.TemporaryDirectory() as d:
        pathlib.Path(d,'a.nl').write_text(make(a).replace('if (c)','if (i == usize(0))') if KNOWN else make(a))
        for c in C:
            for e in(['--check','a.nl'],['--emit-c-library','l','a.nl']):
                p=subprocess.run([c,*e],cwd=d,capture_output=True,text=True); m=re.search(r'\[([A-Z0-9-]+)\]',p.stderr); R.append('ok' if p.returncode==0 else m[1] if m and p.returncode in(3,4) else f'exit {p.returncode}')
    return a,a[1]!='read' if KNOWN else good(a),R
if __name__=='__main__':
    ids='--ids' in sys.argv; C=[os.path.abspath(x) for x in sys.argv[1:] if x[:2]!='--']; L=[*(known() if KNOWN else every())]; good=(lambda a:a[1]!='read') if KNOWN else globals()['good']; N=collections.Counter; K=list(AX)
    print('right',sum(map(good,L)),'wrong',sum(not good(a) for a in L),'sha256',hashlib.sha256(''.join(map(make,L)).encode()).hexdigest()); T=[*ThreadPoolExecutor(4).map(one,[(a,C) for a in L])]
    for v,c in enumerate(C):
        r=lambda t:t[2][2*v:2*v+2]; B=[t for t in T if not t[1]]; G=[t for t in T if t[1]]; w=[t for t in B if 'ok' in r(t)]; no=[t for t in G if r(t)[0]!='ok']
        print(f'{os.path.basename(c)}: WRONG ACCEPTED {len(w)} of {len(B)}; wrong, refused with',N(r(t)[0] for t in B if r(t)[0]!='ok').most_common(5)); print('  right accepted',len(G)-len(no),'of',len(G),'refused with',N(r(t)[0] for t in no).most_common(5),'| check and C differ',sum((r(t)[0]=='ok')!=(r(t)[1]=='ok') for t in T))
        for x,n in((w,'wrong accepted'),(no,'right refused')):
            if x: print(f'  {n} by',{k:dict(N(t[0][i] for t in x)) for i,k in enumerate(K)})
            if ids: print('   ',[t[0] for t in x])
    if len(C)>1: print('LOST',sum(t[1] and t[2][2]=='ok'!=t[2][0] for t in T),'another answer',sum(t[2][:2]!=t[2][2:] for t in T))
